# md2cv

My CV pipeline: one master CV in Markdown, a tailored copy per job application, and a single command that renders each into a clean, ATS-friendly A4 PDF that's ready to attach.

[`base/master/cv.md`](base/master/cv.md) is my actual CV, and [`base/master/Christopher Ewen CV.pdf`](base/master/Christopher%20Ewen%20CV.pdf) is what md2cv turns it into.

## Why

Tailoring a CV in Word for every application is slow, and the formatting drifts between versions. Keeping CVs as Markdown means:

- **Content and layout stay separate.** I edit text, and the stylesheet in `md2cv.py` handles typography the same way every time.
- **Every application is a diff.** `diff base/master/cv.md applications/acme/cv.md` shows exactly how a CV was tailored.
- **ATS-friendly output.** Single column, real text, no tables or text boxes, so applicant tracking systems parse it correctly.
- **It works well with AI tools.** I drop the job description into the application folder as `jd.txt` and have an AI coding assistant tailor `cv.md` against it. Then I review the diff and render the PDF.

## How it works

```
base/master/        the master CV: send its PDF as-is, or copy it to start a tailored version
applications/<co>/  one folder per application (kept in a private repo)
    jd.txt          the job description
    cv.md           tailored CV
    cover.md        cover letter (optional)
    notes.md        interview prep (optional, never rendered)
md2cv.py            markdown -> PDF
Makefile            new / pdf / all shortcuts
```

`md2cv.py` converts the Markdown to HTML, applies a small print stylesheet and renders it with [WeasyPrint](https://weasyprint.org/):

- the first `# ` heading is your name, and the line under it becomes a compact contact line
- `##` headings become accented section headings, and `###` headings become role titles that stay attached to their first bullet
- the PDF is named `<Your Name> CV.pdf` next to the Markdown, so it's ready to attach without renaming
- any `cover*.md` file automatically renders as a letter, with wider margins and larger type

## Setup

```
# macOS
brew install uv pango   # pango is the text renderer WeasyPrint needs

# Arch Linux
sudo pacman -S uv pango ttf-liberation   # Liberation Sans stands in for Helvetica/Arial

uv sync
```

Fonts fall back from Helvetica Neue to Helvetica and Arial, so PDFs built on other machines may look slightly different.

## Usage

```
make new APP=acme    # copies base/master/cv.md to applications/acme/cv.md
# tailor applications/acme/cv.md (and add cover.md if needed)
make pdf APP=acme    # renders cv.md and cover*.md in that folder
make all             # re-renders every CV and cover letter
```

Or call it directly:

```
uv run md2cv.py cv.md [--accent "#1a5276"] [--font-size 10] [--letter] [--out cv.pdf]
```

## Licence

The code is released under the MIT License (see `LICENSE`). The CV content in `base/` is my personal information. Please don't reuse it, but feel free to replace it with your own.
