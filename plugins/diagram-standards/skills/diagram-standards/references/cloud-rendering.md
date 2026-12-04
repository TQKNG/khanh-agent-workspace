# Cloud rendering

## Requirements

Use a GitHub repository with Actions enabled and permission to write the working branch and workflow files.
Use the user's connected GitHub tools or authenticated checkout.
Do not request account tokens in chat.
No local draw.io app, Visio or .NET installation is needed for this route.
GitHub-hosted runner usage follows the repository's Actions allowance.

## First run

Run from a target checkout:
```bash
bash <skill-root>/scripts/setup_ci.sh <repo-root>
```
This copies `.github/workflows/export-diagrams.yml` and two helpers under `.diagram-standards/`.
If an existing workflow differs, review it and preserve its customizations.
Use `--force` only when replacing that workflow is appropriate to the user's request.
When only connector writes are available, create the same files from the bundled sources.

Commit the workflow, both helpers, the filled `.drawio` source and its `.mmd` input if present on a working branch.
Use the authorization already supplied by the task.
If repository writes or Actions are unavailable, explain the exact blocker.
Do not replace automated export with an unverified image.

## Follow the render

Locate the workflow run for the exact source commit and working branch.
Wait for its jobs to finish, inspect failures and fix their cause.
The workflow installs a pinned draw.io renderer, Xvfb and Roboto on the runner.
It validates each source and exports PNG and SVG at 2x with a 20px border.
For each PNG it writes a `<doc-number>.png.json` receipt containing source and PNG SHA-256 hashes.
The workflow uploads `diagram-exports-<source-commit>` and commits the outputs to the source branch.

Fetch the current source, PNG and receipt together.
Do not use a source check, an installed workflow or an artifact from another revision as proof of completion.
Run the final validator with `--png`.
Inspect the actual PNG before delivering it.

If branch policy prevents the bot's commit, the artifact may still exist.
Retrieve and verify it, then add the outputs through the normal authorized review process.
If a newer source commit supersedes the run, follow the newer run instead.
Never force-push to get an old export onto the branch.

## Existing diagrams

Regenerate UML draw.io from adjacent Mermaid before the first render with this version.
The new converters record a source hash that prevents stale Mermaid conversions.
Keep image exports, SVG previews and receipts together.
A receipt verifies bytes and freshness, not architecture accuracy or all visual defects.
