# GradientCIO plugins for Claude

Public plugin marketplace for [Gradient CIO](https://www.gradientcio.com) clients. See the [Claude setup guide](https://www.gradientcio.com/claude) and [platform overview](https://www.gradientcio.com/platform).

## Install

Pick the option that matches how you use Claude. Every option installs the same **gradient-cio** plugin from this repository: `Gradient-AO/claude-plugin`.

### For your whole organization (Team and Enterprise admins) — recommended

1. In Claude, open **Organization settings → Plugins & skills → Add**.
2. Add this repository, `Gradient-AO/claude-plugin`, as a marketplace. If your settings only accept a GitHub repository your organization owns, fork or mirror this repository into your GitHub organization and add that copy instead (keep it in sync to receive updates).
3. Turn on **auto-sync** (auto-update) and enable **gradient-cio** for your members.

Members then get the plugin, and every new version, without doing anything.

### Claude desktop (Cowork), for yourself

**Customize → Plugins → Add marketplace →** `Gradient-AO/claude-plugin`, then install **gradient-cio**.

### Claude Code

```
/plugin marketplace add Gradient-AO/claude-plugin
/plugin install gradient-cio@gradientcio
```

### After installing (everyone)

1. Sign in to the **GradientCIO** connector once when Claude asks. Your GradientCIO account decides which data and modules you can use.
2. Choose **Sonnet** in Cowork's model picker or run `/model sonnet` in Claude Code. Claude writes the answer or report; Gradient supplies the data and analytics. The connector does not run a language model for the tool call, and the plugin cannot set or block models in your Claude session.
3. Ask Claude to run **gradient-setup**. It checks your connection and licensed modules and shows which Gradient skills are ready.

**Claude Enterprise admins:** In **Organization settings → Models**, [set Sonnet as the default](https://support.claude.com/en/articles/15330088-set-a-default-model-for-your-organization) and [disable Fable under Model access](https://support.claude.com/en/articles/15694740-manage-model-access-for-your-organization) if it must not be used. Setting a default alone does not block Fable.

## Updates

New versions are published to this repository; see [CHANGELOG.md](CHANGELOG.md). How you receive them depends on how you installed:

| Installed through | How updates arrive |
|---|---|
| Organization settings | Automatically, with auto-sync on |
| Claude desktop (Cowork) | Update the marketplace from **Customize → Plugins** |
| Claude Code | Turn on auto-update once: `/plugin` → **Marketplaces** → **gradientcio** → **Enable auto-update**. New versions then install at startup (run `/reload-plugins` to apply mid-session). To update by hand: `/plugin marketplace update gradientcio` |

Changes to the GradientCIO connector itself reach you immediately and need no plugin update.

## What's included

See [plugins/gradient-cio/README.md](plugins/gradient-cio/README.md) and [CHANGELOG.md](CHANGELOG.md).

## Maintainers

Follow [CLAUDE.md](CLAUDE.md) at the repository root: it is the single source for the change, test, versioning, and release process. Edit the renderer and style guide only in `plugins/gradient-cio/shared/`, then run `python plugins/gradient-cio/tools/sync_shared.py`.

Validation policy shared by multiple JSON reports lives in `plugins/gradient-cio/shared/report_constants.py`; generic report contracts live in `plugins/gradient-cio/shared/report_json_validator.py`, and construction contracts live in `plugins/gradient-cio/shared/construction_report_validator.py`. Skill-local validators retain their small `parents[3]` path bootstrap so they can be invoked directly from a skill while importing the plugin-level shared modules.

`plugins/gradient-cio/tests/run_tests.py` is the test entry point. It orchestrates the focused modules under `plugins/gradient-cio/tests/suites/`; use `--static` for the fast contract and validator lane, or run it without flags for the complete PDF, PowerPoint, layout, and release-quality regression suite. CI checks manifest version parity and shared-file sync before installing the heavier renderer dependencies.

## License

Apache-2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)). The license does not cover the GradientCIO name, logo or report design.

Privacy: [Gradient CIO Privacy Policy](https://www.gradientcio.com/privacy) · [Terms of Service](https://www.gradientcio.com/terms) · [Security](https://www.gradientcio.com/security)

Questions: support@gradientcio.com
