"""Turn a dsa-review body.html into a PDF using headless Edge or Chrome.

Usage: python render_pdf.py body.html out.pdf --title "Two Sum"

Custom tags handled here:
  <code-file src="optimal.cpp"></code-file>    whole file, highlighted, line numbers
  <code-block lang="cpp">...</code-block>      short snippet, highlighted
Paths in src are relative to body.html.

Needs: pip install pygments pypdf, plus Edge or Chrome (or set BROWSER_PATH).
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name, get_lexer_for_filename
from pygments.util import ClassNotFound
from pypdf import PdfReader

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

CSS = """
@page { size: A4; margin: 16mm 15mm 17mm;
  @bottom-left { content: "__TITLE__"; font: 8pt "Segoe UI", Arial, sans-serif; color: #6b7280; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt "Segoe UI", Arial, sans-serif; color: #6b7280; } }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10.5pt/1.5 "Segoe UI", "Helvetica Neue", Arial, sans-serif; color: #1b2130; }
h1 { font-size: 23pt; line-height: 1.15; margin: 0; letter-spacing: -.01em; }
h2 { font-size: 14.5pt; margin: 22px 0 7px; padding-top: 9px; border-top: 1px solid #d5d9e2; }
h2 small { font-size: 9.5pt; font-weight: 400; color: #5d6679; margin-left: 6px; }
h3 { font-size: 11.5pt; margin: 15px 0 5px; }
h1, h2, h3 { break-after: avoid; }
p { margin: 6px 0; orphans: 3; widows: 3; }
ul { margin: 6px 0; padding-left: 19px; } li { margin: 3px 0; }
.meta { color: #5d6679; font-size: 9.5pt; }
code { font-family: "Cascadia Mono", Consolas, Menlo, monospace; font-size: .9em; background: #eef0f5; padding: 1px 4px; border-radius: 3px; overflow-wrap: anywhere; }

.verdict { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 13px 0 10px; break-inside: avoid; }
.verdict > div { background: #f1f3f8; border-radius: 6px; padding: 8px 11px; }
.verdict span { display: block; font-size: 8.5pt; color: #5d6679; }
.verdict b { font-size: 11.5pt; line-height: 1.3; display: block; }

table { width: 100%; border-collapse: collapse; margin: 9px 0; font-size: 9.5pt; line-height: 1.42; }
th { text-align: left; font-weight: 600; color: #5d6679; border-bottom: 1.5px solid #aab1c0; padding: 4px 8px 4px 0; }
td { vertical-align: top; border-bottom: 1px solid #e2e5ec; padding: 6px 8px 6px 0; }
thead { display: table-header-group; } tr { break-inside: avoid; }
td.good, td.warn, td.bad { font-weight: 600; }
.good { color: #11693f; } .warn { color: #8a5200; } .bad { color: #b3261e; }
.verdict .good { background: #e5f4ec; } .verdict .warn { background: #fdf1dc; } .verdict .bad { background: #fbe9e7; }

.cx { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0; break-inside: avoid; }
.cx > div { border: 1.5px solid #2f4b9b; border-radius: 6px; padding: 8px 12px; }
.cx b { font-size: 12.5pt; color: #2f4b9b; } .cx p { margin: 2px 0 0; font-size: 9.5pt; } .cx p b { font-size: inherit; color: inherit; }

.issue { margin: 11px 0 14px; break-inside: avoid; }
.tag { font-size: 8.5pt; font-weight: 600; border-radius: 3px; padding: 2px 7px; margin-right: 4px; background: #eef0f5; color: #485061; }
.tag.bad { background: #fbe9e7; color: #b3261e; } .tag.warn { background: #fdf1dc; color: #8a5200; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.pair > div { min-width: 0; } .pair small { color: #5d6679; }
.pair .code { margin-top: 2px; }
.callout { background: #eaeffb; border-radius: 6px; padding: 9px 13px; margin: 11px 0; break-inside: avoid; }
blockquote { margin: 9px 0; padding: 10px 15px; background: #f1f3f8; border-radius: 6px; font-size: 11pt; break-inside: avoid; }

.code { background: #f7f8fb; border: 1px solid #dfe3eb; border-radius: 6px; padding: 8px 11px; margin: 9px 0; }
.code pre { margin: 0; font: 8.8pt/1.48 "Cascadia Mono", Consolas, Menlo, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
.code .linenos { color: #9aa1b0; padding-right: 12px; user-select: none; }
td .code { margin: 4px 0 1px; padding: 4px 8px; } td .code pre { font-size: 8.2pt; }
.code.short { break-inside: avoid; }
sup { font-size: .72em; line-height: 0; }
svg, img { max-width: 100%; }
"""


def code_html(source, lexer, line_numbers):
    source = source.replace("\r\n", "\n").expandtabs(4).strip("\n")
    formatter = HtmlFormatter(nowrap=False, linenos="inline" if line_numbers else False, cssclass="hl")
    # Short listings stay on one page; long ones are allowed to split.
    short = " short" if source.count("\n") < 40 else ""
    return f'<div class="code{short}">{highlight(source, lexer, formatter)}</div>'


def expand_code(body, base):
    def from_file(match):
        path = base / match.group(1)
        if not path.is_file():
            sys.exit(f"code-file not found: {path}")
        try:
            lexer = get_lexer_for_filename(path.name, stripnl=False)
        except ClassNotFound:
            lexer = get_lexer_by_name("text")
        return code_html(path.read_text(encoding="utf-8-sig"), lexer, True)

    def from_block(match):
        try:
            lexer = get_lexer_by_name(match.group(1), stripnl=False)
        except ClassNotFound:
            lexer = get_lexer_by_name("text")
        # Only these three: html.unescape would also turn "&&notFound" into a symbol.
        text = match.group(2).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
        return code_html(text, lexer, False)

    body = re.sub(r'<code-file\s+src="([^"]+)"\s*(?:/>|>\s*</code-file>)', from_file, body)
    return re.sub(r'<code-block\s+lang="([^"]+)"\s*>(.*?)</code-block>', from_block, body, flags=re.S)


def tidy(body):
    """Small fixes applied to everything except code listings."""
    def fix(text):
        text = re.sub(r"\b10\^(\d+)", r"10<sup>\1</sup>", text)
        # A header row in <thead> repeats when the table continues on a new page.
        text = re.sub(r"(<table[^>]*>)\s*(<tr>\s*<th.*?</tr>)", r"\1<thead>\2</thead>", text, flags=re.S)
        # Let long inputs wrap after a comma rather than inside a number.
        return re.sub(r"<code>(.*?)</code>", lambda m: m.group(0).replace(",", ",<wbr>"), text, flags=re.S)

    parts = re.split(r"(<code-block.*?</code-block>)", body, flags=re.S)
    return "".join(p if p.startswith("<code-block") else fix(p) for p in parts)


def find_browser():
    override = os.environ.get("BROWSER_PATH")
    for candidate in ([override] if override else []) + BROWSERS:
        if Path(candidate).is_file():
            return candidate
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("No Edge or Chrome found. Set BROWSER_PATH to the browser's executable.")


def print_pdf(page, out):
    work = Path(tempfile.mkdtemp(prefix="dsa-review-"))
    try:
        source, target = work / "page.html", work / "page.pdf"
        source.write_text(page, encoding="utf-8")
        # A separate profile, so this works while the user's own browser is open.
        subprocess.run(
            [find_browser(), "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
             f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={target}", source.as_uri()],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        # On Windows the launcher can return before the file is complete.
        for _ in range(60):
            if target.is_file() and b"%%EOF" in target.read_bytes()[-64:]:
                break
            time.sleep(0.5)
        else:
            sys.exit("The browser did not produce a PDF.")
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copyfile(target, out)
        except PermissionError:
            sys.exit(f"Can't write {out}. It is probably open in a PDF viewer.")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("body", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--title", required=True)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    raw = args.body.read_text(encoding="utf-8-sig")
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    left = re.findall(r"«[^»]*»", raw)
    if left:
        sys.exit("Unfilled template placeholders: " + "; ".join(left[:5]))

    body = expand_code(tidy(raw), args.body.resolve().parent)
    css = CSS.replace("__TITLE__", args.title.replace("\\", "").replace('"', "'"))
    css += HtmlFormatter(style="friendly").get_style_defs(".hl") + "\n.hl { background: none; }"
    page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f"<title>{html.escape(args.title)}</title><style>{css}</style></head><body>{body}</body></html>")
    print_pdf(page, args.out.resolve())
    print(f"{args.out.resolve()} ({len(PdfReader(args.out).pages)} pages)")


if __name__ == "__main__":
    main()
