# diagram-standards

Create an editable architecture diagram and a checked PNG from repository context using approved draw.io templates.
The default workflow renders in GitHub Actions, so users need no local drawing application.

## Getting started

Install this plugin through the repository's marketplace, then ask your coding agent:

> Inspect this repository and create a system context diagram using diagram-standards.
> Follow the approved template, validate the source, automatically export a PNG and inspect the result.
> Ask if the architecture is unclear.

The agent needs repository access and permission to create the export workflow on a working branch.
GitHub Actions must be enabled.
Python 3 runs the generation and validation scripts in the agent's execution environment.
The plugin supplies no GitHub credentials or connector.

## What it does

- Chooses an approved C4 or UML template.
- Creates editable draw.io sources, converting Mermaid for sequence, class and state views.
- Runs explicit XML, metadata, font, fill-colour and freshness checks.
- Sets up cloud PNG rendering once per repository.
- Verifies each PNG against its current source and inspects the image before delivery.
- Optionally embeds the image in Markdown or Mintlify documentation.

Keep sources in `diagrams/src` and exports in `images/diagrams`.
Mintlify is optional.
The package uses skills and scripts, with no MCP server or automatic lifecycle hooks.

## Updating from 0.3.1

Validation now runs explicitly as part of the workflow instead of through a Claude hook.
An installed export workflow no longer counts as a completed image.
Update the installed workflow and helper files after reviewing existing customizations.
Regenerate UML diagrams from Mermaid so their source hashes are recorded.
Keep the PNG receipt with the exported image.
Version 0.4.0 reports missing rendering access as an incomplete task rather than asking for manual export.

## Checks and limits

Source checks do not prove architecture accuracy or detect every shape or layout defect.
The renderer checks PNG integrity, current source hashes, installed Roboto and SVG font declarations.
The agent must still inspect the actual image for font appearance, clipping and connector issues.
Use the repository's test suite before distribution.
Public directory publication requires complete publisher/listing metadata and successful submission checks.

## Updating a template

Replace its file in `skills/diagram-standards/templates` while preserving its approved styles.
If title-block cell IDs change, update `scripts/new_diagram.py` and `references/template-catalog.md`.
