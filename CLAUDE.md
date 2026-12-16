# Maintainer guide (read this first)

This repo is a **public** Claude plugin marketplace. Clients install from it directly, so everything on `main` ships.

## Layout
- `.claude-plugin/marketplace.json` — marketplace `gradientcio`; lists each plugin with its `version`.
- `plugins/gradient-cio/` — the plugin. `.claude-plugin/plugin.json` (name, version), `.mcp.json` (GradientCIO connector URL, no credentials), `skills/<name>/SKILL.md`, `shared/` (canonical report renderers and standards), `tools/`, `tests/`, and pinned `requirements-test.txt`.
- `CHANGELOG.md`, `README.md` (client install instructions).

## Rules
1. **Never commit secrets, client data or client names.** No API keys, tokens, real portfolio data or client-specific branding. `branding.json` stays blank on `main`. Public report examples use illustrative names with a compact `not client data` cover disclosure and a full appendix disclosure; CI-only fixtures may use `(TEST)`.
2. Edit shared files in `plugins/gradient-cio/shared/`, then run `python plugins/gradient-cio/tools/sync_shared.py` to copy them into every skill. Never hand-edit the per-skill copies.
3. Skill folder name = `name:` in its SKILL.md frontmatter.

## Making a change (every time)
1. Work on a branch: `git checkout -b <short-change-name>`.
2. Make the change. If shared files changed, run `sync_shared.py`.
3. Bump the version in **both** `plugins/gradient-cio/.claude-plugin/plugin.json` and the matching entry in `.claude-plugin/marketplace.json` (semver: patch = fixes/wording, minor = new skill or feature, major = breaking change). Then run `python plugins/gradient-cio/tools/sync_shared.py`; it regenerates the release metadata packaged with every skill. Clients only receive an update when the version changes.
4. Add an entry at the top of `CHANGELOG.md`.
5. Checks:
   - **Pre-push (automatic):** enable once per clone with `git config core.hooksPath .githooks`. The hook runs `python plugins/gradient-cio/tools/quick_checks.py` (version match, shared-file sync, skill catalog, tool reference check, `claude plugin validate .`) and blocks the push if any fail. Never bypass it with `--no-verify`.
   - **Local release gate (before push):** install `plugins/gradient-cio/requirements-test.txt` plus Poppler, qpdf, LibreOffice and Inter, then run `python plugins/gradient-cio/tools/release_quality_gate.py`. It runs fast release checks, skill packaging checks, the full test suite, skill routing evaluation, and `claude plugin validate .`.
   - **GitHub `Plugin fast checks`:** runs deterministic manifest, sync, catalog, tool-reference and packaging checks without Claude or renderer dependencies. Configure this job as a required check on `main`. The separate full test and example-render job remains informational; the local release gate still covers Claude routing.
   - if the change alters report layout, regenerate the reference examples on Linux (CI or an Ubuntu 24.04 container) with `python plugins/gradient-cio/tools/generate_examples.py` (`tools/generate_golden_example.py` for the golden report) and review them; `tools/render_example_thumbnails.py` and `tools/check_visual_regression.py` render and compare two thumbnail sets on demand. Use `tools/build_pptx_template.py` and `tools/update_gradient_master.py` when updating the PowerPoint master template (`assets/gradient-master.potx`).
   - if the change affects the GradientCIO connector contract, setup probes or skill tool requests: follow **Connector contract changes** below.
   - a secrets scan: `git diff main --stat` plus `grep -rInE "(api[_-]?key|secret|token|password|bearer)" plugins/ | grep -v -i "no credentials"` and review any hits.
6. After the local release gate passes, commit with a clear message, push the branch, open a PR, then merge to `main` (squash). Merging to `main` publishes: the `mirror` workflow copies `main` to the private org marketplace and the Claude app picks it up automatically.
7. Tag the release: `git tag v<version> && git push origin v<version>`, and create a GitHub release with the changelog entry (`gh release create v<version> --notes-from-tag` or paste the notes).
8. Report back: the new version, what changed, and the client update line: `/plugin marketplace update gradientcio`.

## Connector contract changes

1. Update `plugins/gradient-cio/skills/gradient-setup/references/contracts.json`, the adjacent `skill-requirements.md`, and any affected skill examples. If the advertised surface changes, reconcile `plugins/gradient-cio/tests/fixtures/connector-tool-surface.json` and its explicit exclusions.
2. From the matching `gradientao` checkout, set `GRADIENT_PLUGIN_ROOT` to the plugin candidate checkout (or use the default sibling `claude-plugin` checkout). For tool catalog changes run `pnpm --filter @gradientcio/app-mcp run generate:plugin-public-tools`, then review the generated `shared/public-tools.json` diff. Run `pnpm --filter @gradientcio/app-mcp run check:plugin-candidate` to verify the catalog, advertised tools and request schemas without calling a deployed connector.
3. For coordinated changes, dispatch **Gradient MCP CI** on the matching `gradientao` ref with `plugin_candidate_sha` set to the full plugin commit SHA and `baseline_sha` set to the prior MCP release commit. Normal MCP CI compares the catalog with plugin `main`; it does not validate an unpublished plugin candidate's requests.
4. Run the gradient-setup full self-test read-only against the intended live connector before publication. Record reproducible failures with the error code, HTTP status and request ID when available. Skip governed import writes in this check.

On the public repository, enable GitHub secret scanning and push protection alongside the pre-push review.
