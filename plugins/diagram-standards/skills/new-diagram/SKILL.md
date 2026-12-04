---
name: new-diagram
description: >-
  Create a new diagram using an approved draw.io template and deliver its editable source and verified PNG.
  Use when the user asks for a new diagram, starts a context, component or deployment view,
  or invokes new-diagram with a type and document number.
---

# New diagram

Load the sibling `diagram-standards` skill and follow its end-to-end workflow through PNG delivery.
Resolve script paths from that sibling skill's absolute folder, not the current working directory.

Accept a view type, optional document number and optional title.
Supported types are `sc`, `bc`, `l1-whitebox`, `l1-deployment`, `l2-component`, `seq`, `class` and `state`.
Infer a type from a clear request; ask when the scope is ambiguous.
Reuse the repository's numbering and author when available.
For C4 views, create the source from its template and replace sample architecture with repository evidence.
For `seq`, `class` and `state`, write Mermaid and use the dedicated converter instead of `new_diagram.py`.
Run source validation, render automatically, verify the PNG receipt, and inspect the image.
Deliver the source and PNG together.
Do not stop after creating a template copy.
