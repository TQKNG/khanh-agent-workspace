# Repository layout

| Path | Purpose |
|---|---|
| `diagrams/src/<doc-number>.drawio` | Editable source |
| `diagrams/src/<doc-number>.mmd` | UML input when applicable |
| `images/diagrams/<doc-number>.png` | Checked image for documentation |
| `images/diagrams/<doc-number>.svg` | Vector preview for export inspection |
| `images/diagrams/<doc-number>.png.json` | Receipt binding the current source and PNG hashes |
| `.github/workflows/export-diagrams.yml` | Cloud renderer installed once per repository |
| `.diagram-standards/*.py` | Renderer and validator copied by setup |

A plain Git repository is supported.
Mintlify's `docs.json` is optional.
In Mintlify pages, embed `/images/diagrams/<doc-number>.png`.
In Markdown, calculate the image path relative to the page.
Link the editable source for editors.
After cloud export, keep sources and their matching PNGs and receipts in the same working branch.
Do not describe the page as ready while its PNG is missing.
