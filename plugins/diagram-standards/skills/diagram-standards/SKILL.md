---
name: diagram-standards
description: >-
  Create or update architecture diagrams from repository evidence using approved draw.io templates.
  Use for system or business context, whitebox, deployment, component, sequence, class or state diagrams,
  including requests to convert Mermaid, export a PNG, or embed a diagram in documentation.
---

# Diagram standards

Deliver an editable `.drawio` source and a current PNG together.
Use GitHub Actions as the default renderer so the user needs no local drawing application.
Use the connected GitHub tools or the available checkout to inspect the repository.
This package supplies skills, templates and scripts; it does not supply a GitHub connection or an MCP server.
Run validation explicitly.
Do not depend on automatic hooks.

Resolve this skill's absolute folder once and use it for every script and reference path below.
Run repository commands from the target repository root.
Use `diagrams/src` for sources and `images/diagrams` for exports.
These folders work in a plain Git repository; Mintlify is optional.

## Choose one template

| View | Key | Template | Suggested prefix |
|---|---|---|---|
| System context: one system, people and neighbouring systems | `sc` | system-context.drawio | SC |
| Business context: the same scope in business language | `bc` | business-context.drawio | BC |
| Inside one system: containers | `l1-whitebox` | l1-whitebox.drawio | LVL1_Whitebox |
| Deployment: where the system runs | `l1-deployment` | l1-deployment.drawio | LVL1-DeploymentView |
| Inside one container: components | `l2-component` | l2-component.drawio | LVL2_ComponentView |
| Runtime: one scenario | `seq` | sequence.drawio | SEQ |
| Domain model or interface family | `class` | class.drawio | CLS |
| One entity's lifecycle | `state` | state.drawio | STM |

Keep one level or scenario per diagram.
Use the organization's numbering convention when provided.
Otherwise suggest `<prefix>-<ProductName>-001`, checking for a collision first.
Read `references/template-catalog.md` when the correct view is unclear.

## End-to-end workflow

1. Inspect code, configuration and existing documentation.
   Identify the product, scope, important elements and relationships from that evidence.
   State material assumptions and ask only when missing information changes the diagram.
   Reuse an existing author or the author supplied by the user; ask if neither is available.
2. Create the source using the appropriate branch below.
   Start from approved resources and preserve the title block, legend and visual conventions.
   Replace sample architecture with the actual system before describing the diagram as complete.
3. Run the explicit source check:
   ```bash
   python3 <skill-root>/scripts/validate_diagram.py diagrams/src/<doc-number>.drawio
   ```
   Fix failures before rendering.
   This checks XML, populated metadata, Roboto declarations, approved fills, dangling IDs and paired Mermaid freshness.
   It does not prove architecture accuracy or detect every layout defect.
4. Render automatically using the cloud route in `references/cloud-rendering.md`.
   Install the workflow and helper scripts once, commit the sources on a working branch, and follow the exact workflow run.
   Use a local renderer only when it is already available:
   ```bash
   bash <skill-root>/scripts/export_png.sh diagrams/src/<doc-number>.drawio images/diagrams/<doc-number>.png
   ```
   A missing renderer is a reason to use cloud rendering, not to ask the user to export manually.
   If neither route is available, report the blocker and leave the task incomplete.
5. Retrieve the PNG, SVG preview and render receipt.
   Verify the actual files against the current source:
   ```bash
   python3 <skill-root>/scripts/validate_diagram.py diagrams/src/<doc-number>.drawio --png images/diagrams/<doc-number>.png
   ```
   A configured workflow, a successful source check or an old image is insufficient.
6. Open the PNG and inspect text, fonts, page edges, arrow direction, missing lines, overlaps and legend labels.
   Compare important elements and relationships with the repository evidence.
   Repair focused issues and repeat validation and rendering, up to two repair attempts.
   Report any remaining issue instead of claiming a clean result.
7. Return links to the editable source and PNG with a short check summary.
   When documentation was requested, embed the PNG with descriptive alt text and a caption, and link the source.
   For Mintlify, use `/images/diagrams/<doc-number>.png` and run `mint validate` and `mint broken-links` when available.
   For Markdown, use the correct relative image path.
   Keep changes on a working branch and use the repository's review process.
   Do not publish or merge unless requested.

## Create C4 source

For `sc`, `bc`, `l1-whitebox`, `l1-deployment` and `l2-component`:
```bash
python3 <skill-root>/scripts/new_diagram.py <type> <doc-number> --title "<title>" --author "<author>"
```
Relabel, add or remove shapes of the approved kinds to reflect the repository.
Read `references/style-guide.md` for exact shape and relationship conventions.
Retain the frame, title block and full legend.
C4 relationships use dashed labelled arrows.
Do not apply that C4 rule to UML calls, returns or inheritance.

## Create UML source

For `seq`, `class` and `state`, do not run `new_diagram.py`.
Save Mermaid as `diagrams/src/<doc-number>.mmd` and run the corresponding converter:
```bash
python3 <skill-root>/scripts/mermaid_seq_to_drawio.py diagrams/src/<doc-number>.mmd diagrams/src/<doc-number>.drawio --title "<title>" --number <doc-number> --author "<author>"
python3 <skill-root>/scripts/mermaid_class_to_drawio.py diagrams/src/<doc-number>.mmd diagrams/src/<doc-number>.drawio --title "<title>" --number <doc-number> --author "<author>"
python3 <skill-root>/scripts/mermaid_state_to_drawio.py diagrams/src/<doc-number>.mmd diagrams/src/<doc-number>.drawio --title "<title>" --number <doc-number> --author "<author>"
```
Choose only the matching command.
Read `references/sequence-example.mmd`, `references/class-example.mmd` or `references/state-example.mmd` for supported examples.
For sequence participants, specify kinds with `%% kind Customer=person API=container Repo=component Stripe=system`.
Use solid arrows for sequence calls and dashed arrows for returns.
Respect the supported UML relationship types in the converters.
Keep one scenario and at most six participants per sequence, or at most eight classes per class diagram.
Split a flow when its content does not fit.
Keep the Mermaid source beside draw.io and regenerate after every Mermaid change.
The generator records its Mermaid hash; validation rejects stale conversions.
Manual draw.io edits are not written back to Mermaid.

## Completion criteria

Report success only when the source is saved, the current PNG and receipt pass verification, and the PNG has been visually inspected.
Return unresolved observations honestly.
Font declarations and font availability are automated checks; actual glyph appearance is part of image inspection.
