#!/usr/bin/env python3
"""Renders the Mermaid blocks of figures.md to figures/<name>.svg and figures/<name>.png.

    python3 docs/report/render-figures.py <path to mermaid.min.js> [<port>]

Mermaid needs a browser to measure text, so this script does not draw anything itself. It
serves one page on 127.0.0.1 and waits; open the address it prints in any browser. The page
draws each block with the Mermaid bundle given on the command line, sends the drawings back,
and the script writes them and exits.

Needs a Mermaid 11 bundle (https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js).
Each block in figures.md must follow a line `<!-- figure: name -->`.
"""

import http.server
import json
import pathlib
import re
import sys
import threading

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "figures"
LIMIT = 20 * 1024 * 1024
STARTS = {"svg": b"<svg", "png": b"\x89PNG\r\n\x1a\n"}

PAGE = """<!doctype html><meta charset="utf-8"><title>gradgown figures</title>
<style>body { margin: 16px; background: white; font-family: Helvetica, Arial, sans-serif; }</style>
<p id="status">Rendering…</p>
<script src="/mermaid.min.js"></script>
<script type="module">
const SCALE = 3;  // PNG pixels per SVG unit; three keeps a full-width figure sharp in print
const status = document.getElementById("status");

async function send(path, body, type) {
  const answer = await fetch(path, { method: "POST", body, headers: { "Content-Type": type } });
  if (!answer.ok) throw new Error(path + ": " + answer.status + " " + await answer.text());
}

async function draw(figure) {
  const holder = document.createElement("div");
  document.body.append(holder);
  holder.innerHTML = (await mermaid.render("figure-" + figure.name, figure.source)).svg;
  const svg = holder.querySelector("svg");
  const [, , width, height] = svg.getAttribute("viewBox").split(/\\s+/).map(Number);
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);
  svg.style.removeProperty("max-width");
  const text = new XMLSerializer().serializeToString(svg);
  await send("/figure/" + figure.name + ".svg", text, "image/svg+xml");
  if (text.includes("<foreignObject")) {
    await send("/note", figure.name + ".svg has HTML labels: Word, LaTeX and Inkscape may not show its text", "text/plain");
  }

  const image = new Image();
  image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(text);
  await image.decode();
  const canvas = document.createElement("canvas");
  canvas.width = Math.ceil(width * SCALE);
  canvas.height = Math.ceil(height * SCALE);
  const context = canvas.getContext("2d");
  context.fillStyle = "white";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
  const png = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
  if (!png) throw new Error("the browser would not turn the drawing into a PNG");
  await send("/figure/" + figure.name + ".png", png, "image/png");
}

let failures = 0;
try {
  const figures = await (await fetch("/figures.json")).json();
  // Labels are drawn as SVG text, not as HTML inside the SVG, so that Word, LaTeX and
  // Inkscape can read the files.
  mermaid.initialize({
    startOnLoad: false, theme: "neutral", htmlLabels: false,
    fontFamily: "Helvetica, Arial, sans-serif",
    flowchart: { useMaxWidth: false, htmlLabels: false }, er: { useMaxWidth: false },
  });
  for (const figure of figures) {
    try {
      await draw(figure);
    } catch (error) {
      failures += 1;
      await send("/note", figure.name + " failed: " + error, "text/plain");
    }
  }
} catch (error) {
  failures += 1;
  await fetch("/note", { method: "POST", body: "failed: " + error });
}
status.textContent = failures ? "Finished with " + failures + " failure(s); see the terminal" : "Done";
status.id = failures ? "failed" : "done";
await fetch(failures ? "/failed" : "/done", { method: "POST", body: "" });
</script>"""


def figures():
    text = (HERE / "figures.md").read_text(encoding="utf-8")
    return dict(re.findall(r"<!-- figure: ([\w-]+) -->\n```mermaid\n(.*?)```", text, re.S))


class Handler(http.server.BaseHTTPRequestHandler):
    def reply(self, status, body=b"", kind="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, PAGE.encode(), "text/html; charset=utf-8")
        elif self.path == "/mermaid.min.js":
            self.reply(200, self.server.mermaid.read_bytes(), "text/javascript; charset=utf-8")
        elif self.path == "/figures.json":
            listing = [{"name": name, "source": source} for name, source in self.server.figures.items()]
            self.reply(200, json.dumps(listing).encode(), "application/json")
        else:
            self.reply(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > LIMIT:
            return self.reply(413, b"too large")
        body = self.rfile.read(length)
        if self.path == "/note":
            print(body.decode("utf-8", "replace"), flush=True)
            return self.reply(204)
        if self.path in ("/done", "/failed"):
            self.reply(204)
            self.server.outcome = 0 if self.path == "/done" else 1
            return self.server.finished.set()
        match = re.fullmatch(r"/figure/([\w-]+)\.(svg|png)", self.path)
        if not match or match.group(1) not in self.server.figures:
            return self.reply(404, b"not a figure of figures.md")
        name, kind = match.groups()
        if not body.startswith(STARTS[kind]):
            return self.reply(400, b"not what the extension says")
        (OUT / f"{name}.{kind}").write_bytes(body + (b"\n" if kind == "svg" else b""))
        print(f"{name}.{kind}: {len(body):,} bytes", flush=True)
        self.reply(204)

    def log_message(self, *arguments):
        pass


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8791
    # One thread per connection: a browser opens connections it does not use at once, and
    # a server that takes them one at a time waits on those forever.
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.mermaid = pathlib.Path(sys.argv[1]).resolve()
    server.figures = figures()
    server.outcome = None
    server.finished = threading.Event()
    OUT.mkdir(exist_ok=True)
    print(f"Open http://127.0.0.1:{port}/ in a browser ({len(server.figures)} figures)", flush=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    server.finished.wait()
    server.shutdown()
    sys.exit(server.outcome)


if __name__ == "__main__":
    main()
