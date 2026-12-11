PY := uv run md2cv.py

.PHONY: setup new pdf all

# One-time per machine. macOS needs pango for WeasyPrint: brew install pango
setup:
	uv sync

# make new APP=acme  -> applications/acme/cv.md copied from the master
new:
	@test -n "$(APP)" || (echo "usage: make new APP=<company>" && exit 1)
	mkdir -p applications/$(APP)
	cp -n base/master/cv.md applications/$(APP)/cv.md

# make pdf APP=acme  -> renders cv.md and any cover*.md in that folder
pdf:
	@test -n "$(APP)" || (echo "usage: make pdf APP=<company>" && exit 1)
	$(PY) $(wildcard applications/$(APP)/cv.md applications/$(APP)/cover*.md)

# Re-render every markdown CV and cover letter (never notes.md)
all:
	$(PY) $(wildcard base/*/cv.md applications/*/cv.md applications/*/cover*.md)
