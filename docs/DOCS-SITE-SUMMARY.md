# eeroctl documentation site: summary of changes

This file records how the eeroctl documentation site was built, verified, and deployed, and how to
maintain it. It lives outside `src/content/docs/`, so the site doesn't publish it.

## What changed

The [eeroctl documentation site](https://eeroctl-docs.pages.dev/) replaces the GitHub wiki. It's
an Astro and Starlight site in `docs/`, deployed to Cloudflare Pages on every push to `master`. Its
design, structure, and configuration match the
[eero-api documentation site](https://eero-api-docs.pages.dev/).

### Added

- `docs/`: the Starlight site, scaffolded with the official template
  (`npm create astro@latest docs -- --template starlight --no-install --no-git --no-ai --yes`).
  `docs/` didn't exist before, so nothing was overwritten. The package is `eeroctl-docs` with
  `private: true` and `engines.node` `>=22.23.4` (copied from Astro's own `engines` field).
  Dependencies match eero-api: Astro 7.4, Starlight 0.43.2, `starlight-llms-txt` 0.12.0, Sharp,
  and the fontsource packages for Space Grotesk, Inter, and JetBrains Mono.
- The eero-api design system: `src/styles/theme.css` (identical tokens), `site.css`,
  `reference.css`, the `Hero`, `MarkdownContent`, `InstallStrip`, and `FeatureGrid` components, and
  the eero-api logo and favicon with the `eeroctl` wordmark. The home hero shows a terminal session
  of `eero network list` with placeholder output. The install strip shows Homebrew, pip, uv, and
  pipx, each with a copy button.
- A new tag variant, `api-tag--confirm`, beside the existing `write`, `reboot` (labeled "restarts
  mesh"), and `deprecated` variants.
- `.github/workflows/deploy.yml`: builds `docs/` and deploys `docs/dist` to the Cloudflare Pages
  project `eeroctl-docs`.
- `docs/scripts/check_commands.py`: checks the command pages against the live Click tree.
- `docs/README.md` and this summary.

### Changed

- `README.md`: the Documentation link in the header, the 3.0 migration callout, and the docs table
  point at the site. The docs table links Quick start, Configuration, Commands, Troubleshooting,
  Migration, and `llms.txt`. The eero-api version now reads 8.5.3, which matches the exact pin in
  `pyproject.toml` (it read 8.0.3).
- `pyproject.toml`: `[project.urls]` gains `Documentation = "https://eeroctl-docs.pages.dev/"`.
  Black, isort, mypy, and ruff exclude `docs/` (only `[tool.*]` sections changed).
- `.codacy.yaml`: excludes `docs/package-lock.json`, as eero-api does.
- `.github/workflows/ci.yml`: the docs-only filter matches `^docs/` instead of `^(docs|wiki)/`.
- `src/eeroctl/transformers/events.py`: a code comment that cited the SDK wiki now cites the
  eero-api documentation site.

`.pre-commit-config.yaml` needed no change: its Python hooks run only on Python files, and the
generic hooks (trailing whitespace, end of file, YAML, large files) pass on the new files. The
largest new file, `docs/package-lock.json`, is about 210 KB, under the 500 KB hook limit.

### Removed

- `wiki/` (all seven pages) and `.github/workflows/sync-wiki.yml`.

## Site structure

The sidebar is defined explicitly in `astro.config.mjs`, in the same section order as eero-api.

| Section | Pages |
|---|---|
| Start here | Introduction, Installation, Quick start |
| Configure | Authentication, Credentials and config files, Environment variables, Global options and output |
| Guides | Networks, Devices, Eero nodes, Profiles and schedules, Network settings, Confirmations and safety, Usage and activity, Diagnostics, Scripting and automation, Recipes |
| Commands (collapsed) | Overview, then one page per command group: `auth`, `account`, `network` (a collapsed group with one page per `eero network` subgroup), `eero`, `device`, `profile`, `activity`, `troubleshoot`, `completion` |
| Reference | Exit codes, Environment variables, Output formats |
| Help (collapsed) | FAQ, Troubleshooting |
| Project (collapsed) | Migration guide, Contributing, Use with AI agents, Changelog (external link, new tab) |

Each command page is self-contained: a summary table, then for every subcommand its tags,
description, synopsis, arguments and options tables with defaults, and examples, followed by the
page's output formats and exit codes.

For AI agents, `starlight-llms-txt` publishes `/llms.txt`, `/llms-full.txt`, `/llms-small.txt`,
`/_llms-txt/guides.txt`, and `/_llms-txt/command-reference.txt`. The Use with AI agents page
explains which file to use.

## Verification

| Check | Result |
|---|---|
| `npm run build` | Passes: 57 pages, Pagefind index in `dist/pagefind/`, and `llms.txt`, `llms-full.txt`, `llms-small.txt`, `_llms-txt/guides.txt`, and `_llms-txt/command-reference.txt` in `dist/` |
| Internal links and `#anchors` in `dist/` | 7,093 links checked across 57 HTML pages; 0 missing targets, 0 broken anchors (a purpose-written parser over every page) |
| Sidebar entries served from `dist/` root | 55 internal entries, all HTTP 200, plus all five `llms*.txt` files; the Changelog link opens in a new tab |
| Command coverage (`docs/scripts/check_commands.py`) | 213 of 213 leaf commands have exactly one section; every option and argument documented, none invented; every example uses real flags in a valid position; the overview lists all 213 |
| Accuracy review | An independent reviewer checked about 1,500 example invocations, every options table, tag, quoted message, and `schema` ID against the source. Its first pass found 10 errors, 13 warnings, and 9 style issues; all were fixed except the required "Quick start" page name |
| Repository checks | ruff, isort, black, and mypy pass; pytest: 2,138 passed, 1 skipped, 5 xfailed |
| Hard-constraint grep | 0 hits for the forbidden repo names, paths, and phrases in the docs source, `dist/` (including `llms*.txt`), the README diff, and the workflows. The one intended exception is the `graphify-out/` ignore line in `docs/.gitignore` |
| PII grep | Only placeholders: `you@example.com`, `+15555550100`, `00:00:5e:00:53:xx`, `192.0.2.x`, and `2001:db8::`; the only other dotted quad is the subnet mask `255.255.255.0` |
| Visual checks | Screenshots of the home page, a guide, and a command page in light and dark mode, and the home page at 375 px. 56 pages checked at 375 px: 0 with page-level horizontal scroll. Header background after scrolling: `rgba(10, 13, 18, 0.98)` dark and `rgba(255, 255, 255, 0.98)` light. 0 requests to third-party hosts; fonts load from the bundled fontsource files |

## Deployment decisions

- **Static output only.** No `@astrojs/cloudflare` adapter, no SSR, no committed Wrangler config,
  and no Cloudflare Git integration.
- **Direct Upload project.** The Cloudflare Pages project `eeroctl-docs` was created through the
  Cloudflare API (`POST /accounts/{account}/pages/projects` with production branch `master`). A
  read-back confirmed the subdomain `eeroctl-docs.pages.dev` and no Git source.
- **Root deployment.** `site` is `https://eeroctl-docs.pages.dev` with no `base`.
- **Branch.** `master` is the default branch (confirmed with `gh repo view`), the workflow trigger,
  the `--branch` value, and the Pages production branch, so every push to `master` is a production
  deploy. As in eero-api, the workflow has no `paths` filter.
- **Secrets.** `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are repository secrets, set
  through `gh secret set` with values piped on stdin.
- **Workflow hardening.** `permissions: {}` at the top level, with `contents: read` and
  `deployments: write` on the job; `persist-credentials: false`; no dependency cache
  (`package-manager-cache: false`), so a production deploy never restores a shared cache; one
  production deploy at a time (`cancel-in-progress: false`); Wrangler pinned to 4.171.0; every
  action pinned to the same commit SHAs as eero-api. zizmor 1.31.1 and actionlint 1.7.12 (with
  shellcheck 0.11.0) report no findings. zizmor's `auditor` persona reports two
  `secrets-outside-env` warnings, because the job has no GitHub `environment:`; the default
  persona used in CI hides them, and eero-api has the same shape.

## Wiki retirement

Every user-facing wiki page moved into the site and was rewritten against the current code:

| Wiki page | Site pages |
|---|---|
| `Home.md` | Introduction, home page |
| `CLI-Reference.md` | Commands (overview and group pages), Global options, Exit codes |
| `Configuration.md` | Authentication, Credentials and config files, Environment variables |
| `Usage-Examples.md` | Guides and Recipes |
| `Troubleshooting.md` | Troubleshooting, FAQ |
| `Migration.md` | Migration guide |

`Testing-Checklist.md` was partly accurate, so the accurate part was folded into Contributing as a
"Manual test checklist" section: the pre-release checks and the exit-code table were kept, and
examples that placed `--non-interactive` after the subcommand were corrected (that's a usage error,
exit 2, not exit 8). Its "v8 migration" section was dropped, because it was an internal
data-capture plan and several items were out of date.

The GitHub wiki itself is still enabled. Turn it off in the repository settings
(**Settings** > **General** > **Features** > clear **Wikis**).

### Wiki and code discrepancies

Where the wiki and the code disagreed, the site follows the code:

- **Option placement.** The wiki showed `eero network --output json list`, and `--non-interactive` or `--quiet` after a subcommand. Global-only options must follow `eero`; elsewhere they're a usage error (exit 2), not exit 8. The site places them correctly.
- **`invite respond`.** The wiki said passing both `--accept` and `--decline` exits 2. Click accepts both, and the last flag wins.
- **`notifications mark-read --network-id`.** The local option is declared but ignored; only the global option works.
- **`NO_COLOR`.** The wiki said it's honored; eeroctl always passes an explicit `no_color` value to Rich, so it isn't reliably honored.
- **`troubleshoot ping` and `trace`.** The wiki presented them as ping and traceroute; both return diagnostics or routing data without sending any probe.
- **eero-api version.** The README and wiki cited 8.0.3; `pyproject.toml` pins 8.5.3.
- **`EEROCTL_FORCE`.** The wiki said it skips every confirmation; `eero auth clear` honors only its own `--force`/`-f`.
- **JSON on stdout.** The wiki said stdout always carries the envelope; several reads print plain text such as `No devices found`.
- **SQM and `--force`.** The wiki said `--force` rewrites an unchanged value; SQM skips the unchanged write even with `--force`.
- **Unverified-command table.** The wiki listed several profile and power-saving schedule writes as unverified; the code marks them verified.
- **`profile pause --duration`.** Documented by the wiki and help text, but never sent to the API.
- **`--cadence weekly`** on `activity history` and `categories`: offered by Click, rejected by eero-api.
- **Shell completion.** The wiki presented `eero completion` as working; see the findings below.
- **`--quiet`.** Help text says it suppresses non-essential output; several stderr status lines still print.
- **eero-api network-settings guide.** It treats MLO and the security toggles as only possibly restarting the mesh. eeroctl treats all 29 registered mesh writes as definite restarts that need the typed `REBOOT` phrase. The site follows eeroctl.
- **Example values.** The wiki used real-looking names, IP addresses, and public DNS servers; the site uses documentation-range placeholders.

## CLI and SDK findings not fixed

This change touches documentation only, so these findings remain in the code. The site documents
the current behavior.

About 70 findings were logged while the pages were written. The most important:

- **Shell completion is broken.** `eero completion bash|zsh|fish` print scripts that set `_EERO_COMPLETE=complete_<shell>`, which Click 8.3 ignores, so they never complete anything. The site documents the working `_EERO_COMPLETE=<shell>_source eero` setup line and a known-issue caution. The README still advertises completion.
- **`network show` leaks the guest password.** Its JSON, YAML, and text output include `guest_network_password` in plaintext.
- **Wrong exit codes.** `auth logout` exits 0 after "Failed to logout", `auth login` exits 0 after three wrong codes, `troubleshoot doctor` exits 0 when checks fail, and canceling `auth clear` exits 0 where registry writes exit 8. `network use` saves an unverified ID and exits 0.
- **Inconsistent force flags.** 27 commands define their own `--force`/`-f` and reject `-y` after the command name; the others reject `-f`. `--no-force` can't override a global `--force` on several account and members commands.
- **Help text leaks internal references** ("migration plan", section numbers, issue shorthand, SDK line references). The site rewrites them; the CLI help still shows them.
- **Missing help text.** The 16 factory-built security toggles and `eero port` show no description in `--help`.
- **Prompts before no-op checks.** Many toggles prompt (some for the typed `REBOOT`) before reading whether anything would change.
- **Always-write mesh commands.** `dns caching`, DHCP, WAN, subnets, `device wan-access`, `network reboot`, and `eero updates apply` write every time, so each run restarts the mesh again.
- **Weak success checks.** About 30 writes treat any non-empty response as success.
- **Partial `--output` support.** Many reads accept `--output` only before the command path, honor only `json` (or `json` and `list`), or print plain text such as `No devices found` under `--output json`. `forwards list` nests rules at `.data.data`.
- **`support bundle export -o`.** The short form of `--out` collides with the global `-o`.
- **`profile pause --duration`** is accepted but never used.
- **`--cadence weekly`** is offered but rejected by eero-api.
- **Unused code paths.** `dry_run` and `detail_level` are threaded through the context, but no option sets them.

## Maintaining the command pages

1. When you add, rename, or change a command or option, update its section on the matching page
   under `src/content/docs/commands/` in the same pull request. Each section mirrors
   `eero <command> --help` and the command's source.
2. Set its tags from `WRITE_SPECS` in `src/eeroctl/safety.py`: `write` for every registered write,
   `restarts mesh` when `reboots == "mesh"`, and `confirm` when the risk is medium or high or the
   write restarts the mesh.
3. Add the command to the matching table in `commands/overview.md`.
4. Run the checker from the repository root:

   ```bash
   uv run python docs/scripts/check_commands.py
   ```

   It confirms that every leaf command has exactly one heading, that every option and argument is
   documented and none is invented, that example invocations use real flags, and that the overview
   lists every command.
5. Build the site and check links before you merge:

   ```bash
   cd docs
   npm ci
   npm run build
   ```

Help text must never reach the site verbatim when it contains internal planning references; rewrite
it as user-facing behavior. Use placeholders only in examples.
