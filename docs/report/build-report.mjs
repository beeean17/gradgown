#!/usr/bin/env node
// Builds report.md into report.html and, with Chrome, into report.pdf.
//
//   cd docs/report && npm install && node build-report.mjs [--no-pdf] [--out path.pdf]
//
// The Markdown is rendered with markdown-it; LaTeX between $…$ and $$…$$ is typeset by
// KaTeX. The PDF is printed by a headless Chrome, so the page layout is whatever
// report.css says. Set CHROME to the browser's path if it is not the macOS default.
//
// Two conventions turn plain Markdown into numbered floats, and both read sensibly in
// any other Markdown viewer:
//   - a paragraph that is only an image becomes a figure, and its alt text the caption;
//   - a paragraph that starts with **Table N.**, **Code N.** or **Listing N.** is the caption of the
//     table or code block that follows it.

import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import MarkdownIt from "markdown-it";
import katex from "@vscode/markdown-it-katex";

const here = dirname(fileURLToPath(import.meta.url));
const escape = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

const markdown = new MarkdownIt({ html: true, typographer: true }).use(katex.default ?? katex);
let body = markdown.render(readFileSync(join(here, "report.md"), "utf8"));

// ![caption](figures/name.png) alone in a paragraph -> <figure class="figure-name">
body = body.replace(/<p><img src="([^"]+)" alt="([^"]*)"\s*\/?><\/p>/g, (_, src, alt) => {
  const name = src.split("/").pop().replace(/\.\w+$/, "");
  const caption = alt.replace(/^((?:Figure|Screen) [A-Z]?\d+\.)/, "<strong>$1</strong>");
  return `<figure class="figure-${escape(name)}"><img src="${src}" alt=""><figcaption>${caption}</figcaption></figure>`;
});
// **Table 1.** … / **Code 1.** (or **Listing 1.**) … -> caption of what follows
body = body.replace(/<p>(<strong>(Table|Listing|Code) [A-Z]?\d+\.<\/strong>)/g, (_, label, kind) =>
  `<p class="caption caption-${kind === "Table" ? "table" : "listing"}">${label}`);

// The author line stays a placeholder in the repository, which is public. AUTHOR fills it in
// for the copy that is submitted: AUTHOR="Name 12345678" node build-report.mjs --out submission/report.pdf
if (process.env.AUTHOR) {
  body = body.replace("(Author name, student ID)", escape(process.env.AUTHOR));
}

// a captioned table is named after its number, so that report.css can set its column widths
body = body.replace(/(<p class="caption caption-table"><strong>Table ([A-Z]?\d+)\.<\/strong>.*?<\/p>\s*)<table>/gs,
  (_, caption, number) => `${caption}<table class="table-${number.toLowerCase()}">`);

// the list under "References" is set smaller and ragged
body = body.replace(/(<h2>References<\/h2>\s*)<ol>/, '$1<ol class="references">');

const title = /<h1[^>]*>(.*?)<\/h1>/s.exec(body)?.[1].replace(/<[^>]+>/g, "") ?? "Report";

// The appendix is submitted as a file of its own (pages 7 on, cut from the PDF), so with AUTHOR
// its first page says whose it is and which report it belongs to.
if (process.env.AUTHOR) {
  body = body.replace('<div class="page"></div>', (page) =>
    `${page}\n<p class="appendix-author">Appendix to “${escape(title)}” · ${escape(process.env.AUTHOR)}</p>`);
}
const html = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>${escape(title)}</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<link rel="stylesheet" href="report.css">
<body>
${body}</body>
</html>
`;
writeFileSync(join(here, "report.html"), html);
console.log("report.html written");

// --out <path>: where the PDF goes, relative to this directory (default report.pdf).
const outAt = process.argv.indexOf("--out");
const pdfPath = join(here, outAt > 0 ? process.argv[outAt + 1] : "report.pdf");

if (!process.argv.includes("--no-pdf")) {
  mkdirSync(dirname(pdfPath), { recursive: true });
  const chrome = process.env.CHROME ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
  if (!existsSync(chrome)) {
    console.error(`No browser at ${chrome}. Set CHROME, or open report.html and print it.`);
    process.exit(1);
  }
  const profile = mkdtempSync(join(tmpdir(), "gradgown-report-"));
  const run = spawnSync(chrome, [
    "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
    `--user-data-dir=${profile}`, "--no-pdf-header-footer",
    `--print-to-pdf=${pdfPath}`,
    pathToFileURL(join(here, "report.html")).href,
  ], { encoding: "utf8", timeout: 120_000 });
  rmSync(profile, { recursive: true, force: true });
  if (run.status !== 0) {
    console.error(run.stderr || run.error);
    process.exit(1);
  }
  console.log(`${pdfPath} written`);
}
