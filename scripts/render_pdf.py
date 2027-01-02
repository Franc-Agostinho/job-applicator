"""Render a Markdown CV or cover letter to PDF with headless Chrome or Edge.

Usage:
    uv run --native-tls python scripts/render_pdf.py INPUT.md [--style cv|letter] [-o OUTPUT.pdf]

The style defaults to "letter" if the file name contains "letter", else "cv".
The PDF is written next to the input unless -o is given. An HTML copy is kept
alongside so the layout can be checked in a browser.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser() -> str:
    if env := os.environ.get("JOB_APPLICATOR_BROWSER"):
        return env
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        if found := shutil.which(name):
            return found
    for path in BROWSER_CANDIDATES:
        if Path(path).exists():
            return path
    sys.exit(
        "No Chrome or Edge found. Set JOB_APPLICATOR_BROWSER to the browser's path."
    )


LIST_ITEM = re.compile(r"^\s*([-*+]|\d+\.)\s")


def separate_lists(md_text: str) -> str:
    """Insert a blank line before a list that directly follows a text line.

    Python-Markdown, unlike most renderers, needs that blank line; without it
    the bullets get merged into the preceding paragraph.
    """
    out: list[str] = []
    for line in md_text.splitlines():
        prev = out[-1] if out else ""
        if (
            LIST_ITEM.match(line)
            and prev.strip()
            and not LIST_ITEM.match(prev)
            and not prev.startswith((" ", "\t", "#"))
        ):
            out.append("")
        out.append(line)
    return "\n".join(out)


_SVG = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{}</svg>'
ICONS = {
    "linkedin.com": _SVG.format(
        '<path fill="#0A66C2" d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037'
        "-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046"
        "c.477-.948 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337"
        " 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0"
        " 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9"
        "h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24"
        ' 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'
    ),
    "github.com": _SVG.format(
        '<path fill="#181717" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8'
        " 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724"
        "-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084"
        "-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305"
        " 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0"
        "-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3"
        " 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285"
        "-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0"
        " 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015"
        " 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373"
        '-12-12-12"/>'
    ),
    "mailto:": _SVG.format(
        '<rect x="2" y="4.5" width="20" height="15" rx="2" fill="none"'
        ' stroke="#1a4f8b" stroke-width="2"/><path d="M3 6l9 7 9-7" fill="none"'
        ' stroke="#1a4f8b" stroke-width="2" stroke-linejoin="round"/>'
    ),
    "tel:": _SVG.format(
        '<rect x="6" y="1.5" width="12" height="21" rx="2.5" fill="none"'
        ' stroke="#1a4f8b" stroke-width="2"/><circle cx="12" cy="18.5" r="1.3"'
        ' fill="#1a4f8b"/>'
    ),
}
# The contact line: the first paragraph that holds a mailto: link.
CONTACT_LINE = re.compile(r"<p>(?:(?!</p>).)*?mailto:.*?</p>", re.S)
ANCHOR = re.compile(r'<a href="([^"]+)">')


def add_contact_icons(body: str) -> str:
    """Put an icon in front of each known link in the contact line."""

    def icon_for(match: re.Match[str]) -> str:
        href = match.group(1)
        icon = next((svg for key, svg in ICONS.items() if key in href), "")
        return f"{match.group(0)}{icon}"

    return CONTACT_LINE.sub(lambda m: ANCHOR.sub(icon_for, m.group(0)), body, count=1)


def move_contacts_to_footer(body: str) -> str:
    """Letters: take the contact line out of the header and show it as a page footer."""
    match = CONTACT_LINE.search(body)
    if not match:
        return body
    rest = body[: match.start()] + body[match.end() :]
    return f'{rest}<footer class="contacts">{match.group(0)}</footer>'


def build_html(md_text: str, style: str, title: str) -> str:
    body = markdown.markdown(
        separate_lists(md_text), extensions=["extra", "sane_lists"]
    )
    body = add_contact_icons(body)
    if style == "letter":
        body = move_contacts_to_footer(body)
    css = (TEMPLATES / f"{style}.css").read_text(encoding="utf-8")
    return (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{title}</title><style>{css}</style></head>"
        f"<body class='{style}'>{body}</body></html>"
    )


def render(html_path: Path, pdf_path: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [
                find_browser(),
                "--headless=new",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--user-data-dir={profile}",
                f"--print-to-pdf={pdf_path}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=120,
        )
    if not pdf_path.exists():
        sys.exit(f"Browser ran but no PDF was written to {pdf_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path)
    parser.add_argument("--style", choices=["cv", "letter"])
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()

    src: Path = args.input
    style = args.style or ("letter" if "letter" in src.stem.lower() else "cv")
    pdf = (args.output or src.with_suffix(".pdf")).resolve()
    html = pdf.with_suffix(".html")

    html.write_text(
        build_html(src.read_text(encoding="utf-8"), style, src.stem),
        encoding="utf-8",
    )
    render(html, pdf)
    md_links = {
        u.rstrip("/")
        for u in re.findall(
            r"\]\(((?:https?:|mailto:|tel:)[^)\s]+)\)", src.read_text(encoding="utf-8")
        )
    }
    pdf_links = {
        u.decode("latin-1").rstrip("/")
        for u in re.findall(rb"/URI\s*\(([^)]*)\)", pdf.read_bytes())
    }
    print(pdf)
    print(f"links: {len(pdf_links)} in PDF, {len(md_links)} in Markdown")
    if missing := md_links - pdf_links:
        print("MISSING from PDF:", *sorted(missing), sep="\n  ")


if __name__ == "__main__":
    main()
