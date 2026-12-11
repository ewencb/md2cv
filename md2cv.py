"""Convert a markdown CV into a clean, ATS-friendly PDF.
Usage:
    uv run md2cv.py applications/acme/cv.md
    uv run md2cv.py applications/acme/*.md
    uv run md2cv.py cv.md --out cv.pdf --accent "#1a5276"
Output defaults to "<Name> CV.pdf" (or "<Name> Cover Letter.pdf") next to the
markdown, using the name from the first "# " heading. Files named cover*.md
render in letter mode automatically.
Requires:
    uv sync   (or just: uv run md2cv.py ...)
    (macOS: brew install pango first, WeasyPrint needs it)
"""

import os
import sys
from pathlib import Path

# uv-managed Pythons don't search Homebrew's lib dir, so WeasyPrint can't find pango
if sys.platform == "darwin" and "WEASYPRINT_DLL_DIRECTORIES" not in os.environ:
    os.environ["WEASYPRINT_DLL_DIRECTORIES"] = ":".join(
        d for d in ("/opt/homebrew/lib", "/usr/local/lib") if os.path.isdir(d)
    )

import markdown
import typer
from loguru import logger
from weasyprint import HTML

app = typer.Typer(add_completion=False)

CSS_TEMPLATE = """
@page {{
    size: A4;
    margin: 16mm 16mm 14mm 16mm;
}}
* {{ box-sizing: border-box; }}
body {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 9.5pt;
    line-height: 1.35;
    color: #1c1c1c;
    margin: 0;
}}
/* Name */
h1 {{
    font-size: 20pt;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin: 0 0 2pt 0;
    color: {accent};
}}
/* Contact line: first paragraph after h1 */
h1 + p {{
    font-size: 8.5pt;
    color: #555;
    margin: 0 0 6pt 0;
}}
/* Section headings */
h2 {{
    font-size: 10.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: {accent};
    border-bottom: 0.8pt solid {accent};
    padding-bottom: 1.5pt;
    margin: 10pt 0 4pt 0;
}}
/* Role headings */
h3 {{
    font-size: 9.5pt;
    font-weight: 700;
    margin: 6pt 0 2pt 0;
}}
p {{ margin: 0 0 4pt 0; }}
strong {{ font-weight: 700; }}
ul {{
    margin: 0 0 4pt 0;
    padding-left: 12pt;
}}
li {{
    margin: 0 0 2pt 0;
    padding-left: 2pt;
}}
a {{
    color: {accent};
    text-decoration: none;
}}
/* Keep a role heading attached to its first bullet */
h3 {{ page-break-after: avoid; }}
h2 {{ page-break-after: avoid; }}
li {{ page-break-inside: avoid; }}
"""

# Overrides appended in --letter mode: same fonts and accent, letter proportions.
# Plain braces here (no .format), it is appended after CSS_TEMPLATE is formatted.
LETTER_CSS_EXTRA = """
@page { size: A4; margin: 25mm 30mm; }
body { font-size: BODYPT; line-height: 1.5; }
p { margin: 0 0 9pt 0; }
h1 { font-size: 16pt; }
h1 + p { font-size: 9pt; margin: 0 0 16pt 0; }
"""


def default_out(md_file: Path, text: str, letter: bool) -> Path:
    """'<Name> CV.pdf' or '<Name> Cover Letter.pdf' beside the markdown, name from the first '# ' line."""
    name = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), md_file.stem)
    return md_file.with_name(f"{name} {'Cover Letter' if letter else 'CV'}.pdf")


def render(md_file: Path, out: Path | None, accent: str, font_size: float | None, letter: bool) -> None:
    logger.info(f"Reading {md_file}")
    text = md_file.read_text(encoding="utf-8")
    letter = letter or md_file.stem.startswith("cover")
    out = out or default_out(md_file, text, letter)
    html_body = markdown.markdown(text, extensions=["smarty", "sane_lists"])
    body_size = font_size or 9.5
    css = CSS_TEMPLATE.format(accent=accent).replace("9.5pt", f"{body_size}pt", 1)
    if letter:
        # Letters default to 10.5pt unless the user asked for a size themselves
        letter_size = font_size or 10.5
        css += LETTER_CSS_EXTRA.replace("BODYPT", f"{letter_size}pt")
        logger.info(f"Letter mode: {letter_size}pt body, 25x30mm margins")
    html_doc = f"<html><head><meta charset='utf-8'><style>{css}</style></head><body>{html_body}</body></html>"
    logger.info(f"Rendering PDF -> {out}")
    HTML(string=html_doc).write_pdf(str(out))
    pages_hint = out.stat().st_size / 1024
    logger.success(f"Done: {out} ({pages_hint:.0f} KB)")


@app.command()
def convert(
    md_files: list[Path] = typer.Argument(..., exists=True, readable=True, help="Markdown CV or cover letter files"),
    out: Path = typer.Option(None, "--out", "-o", help="Output PDF path (single input only; defaults to '<Name> CV.pdf' beside the input)"),
    accent: str = typer.Option("#1a5276", "--accent", "-a", help="Accent colour for name, headings and rules"),
    font_size: float = typer.Option(None, "--font-size", "-s", help="Body font size in points (default 9.5, or 10.5 for letters)"),
    letter: bool = typer.Option(False, "--letter", "-l", help="Letter layout: wider margins, larger type, airier paragraphs (automatic for cover*.md)"),
):
    """Render each MD_FILE to a styled single-column A4 PDF."""
    if out and len(md_files) > 1:
        raise typer.BadParameter("--out only works with a single input file")
    for md_file in md_files:
        render(md_file, out, accent, font_size, letter)


if __name__ == "__main__":
    app()
