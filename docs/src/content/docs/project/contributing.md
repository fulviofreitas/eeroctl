---
title: Contributing
description: Set up an eeroctl development environment, run the lint, type, and test checks, write Conventional Commits with DCO sign-off, understand CI, work on this docs site, and run the manual test checklist before a release.
---

Contributions are welcome: bug reports, fixes, new commands, and documentation. This page covers what you need to get a change merged.

## Set up a development environment

You need Python 3.12 or later and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/fulviofreitas/eeroctl.git
cd eeroctl
uv sync --frozen --extra dev
uv run eero --help
```

`--frozen` installs exactly the versions in `uv.lock` without rewriting it. The `dev` extra adds pytest, pytest-asyncio, pytest-cov, black, isort, mypy, and ruff.

Optionally, install the Git hooks from `.pre-commit-config.yaml`, which run whitespace and YAML checks, ruff, isort, black, and mypy on each commit:

```bash
uvx pre-commit install
```

## Run the checks

Run these before every commit, from the repository root. CI runs the same tools.

```bash
uv run ruff check src/ tests/ --fix
uv run isort src/ tests/
uv run black src/ tests/
uv run mypy src/
uv run pytest tests/ -v
```

Code style: PEP 8, double quotes, 100-character lines, and type hints on all code. Tests use pytest with Click's `CliRunner`, and mock only at external boundaries such as the eero-api client.

:::caution[Never run tests against your network]
The test suite doesn't need an Eero account. Don't add tests that call the live API, and never commit real IDs, MAC addresses, IP addresses, email addresses, or tokens in tests or fixtures.
:::

## Commit messages

Commits follow [Conventional Commits](https://www.conventionalcommits.org/), checked by commitlint in CI:

```console
type(optional-scope): short description
```

| Rule | Value |
| --- | --- |
| Types | `feat`, `fix`, `perf`, `refactor`, `docs`, `style`, `test`, `chore`, `ci`, `build`, `revert` |
| Type case | Lowercase |
| Subject | Not empty; no trailing period |
| Header length | 100 characters at most |
| Body and footer lines | 200 characters at most |

Release versions are derived automatically from commit types, so choose the type that describes the change.

### Sign off your commits

Every commit needs a Developer Certificate of Origin (DCO) sign-off. Use `-s` so Git adds it from your configured identity:

```bash
git commit -s -m "fix(device): exit 5 when a MAC address matches no device"
```

The sign-off email must match the commit author. Don't type the `Signed-off-by:` line by hand.

## Pull requests

1. Create a branch from `master`.
2. Make the change, with tests.
3. Run the checks above.
4. Open a pull request and complete the template, including the DCO checklist item.

Changes to `.github/workflows`, `.github/actions`, `CODEOWNERS`, and `renovate.json5` need review from the code owner.

## Continuous integration

The CI pipeline runs on every pull request and every push to `master`:

| Job | What it does |
| --- | --- |
| Detect Changes | Skips the remaining Python jobs when only documentation changed: root `*.md` files, `.md` files under `.github/`, issue templates, `docs/`, and `LICENSE`. The filter is the pattern `^[^/]+\.md$\|^\.github/.+\.md$\|^\.github/ISSUE_TEMPLATE/\|^docs/\|^LICENSE$` in `.github/workflows/ci.yml`. |
| Commit Lint | Checks commit messages. Always runs. |
| Lint & Format | ruff, isort, and black on `src/` and `tests/`. |
| Type Check | mypy on `src/`. |
| Security Scan | Semgrep on `src/`. |
| Test | pytest on Python 3.12, 3.13, and 3.14. |
| CI Success | Passes only when every required job passed. |

After CI passes on `master`, the release workflow uses semantic-release to version the package, publishes to TestPyPI and then PyPI, and updates the Homebrew tap.

This site replaced the GitHub wiki. The `.github/workflows/deploy.yml` workflow builds `docs/` and deploys it to the Cloudflare Pages project `eeroctl-docs` on every push to `master`.

## Work on the documentation site

This site is built with [Astro](https://astro.build/) and [Starlight](https://starlight.astro.build/) from the `docs/` directory. You need Node.js 22.23.4 or later, as set in `docs/package.json`.

```bash
cd docs
npm ci
npm run dev
```

The dev server prints a local URL. `npm run build` builds the static site into `docs/dist/`.

- Pages are Markdown or MDX files in `docs/src/content/docs/`. The sidebar is defined in `docs/astro.config.mjs`.
- Every page needs a `title` and a one- or two-sentence `description` in its frontmatter.
- Use placeholders in every example: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID`, MAC addresses in `00:00:5e:00:53:xx`, and IP addresses in `192.0.2.x` and `2001:db8::`.
- Mark write commands with the tags used on the command pages, and put a caution or danger aside on any command that restarts the mesh.

### Keep command pages in sync

Each page under [Commands](/commands/overview/) mirrors the output of `eero COMMAND --help`: the synopsis, arguments, options, and defaults. When a pull request adds, removes, or changes a command, option, or default, update the matching command page in the **same pull request**. If the change affects a guide, such as a new mesh-restarting write, update the guide and the [mesh restart table](/guides/network-settings/#commands-that-restart-the-mesh) too.

After any command change, run the command-page check from the repository root. It compares the command pages with the live Click command tree and reports anything missing or out of date:

```bash
uv run python docs/scripts/check_commands.py
```

## Manual test checklist

Run these checks against a real network before a release. Most are read-only. For writes, prefer answering N at the prompt: the command exits with code 8 and changes nothing.

### Authentication

- [ ] `eero auth login` completes the sign-in flow.
- [ ] `eero auth status` shows `Valid`, with a `Credential Schema` row.
- [ ] `eero auth status --offline` shows `Stored, not verified` and makes no API call.
- [ ] `eero auth status --check` exits 0 when signed in and 3 when not.
- [ ] `eero auth status --offline --check` exits 2 with `--offline and --check cannot be used together`.
- [ ] `eero --output list auth status` includes a `legacy_backup` line.
- [ ] `EEROCTL_SESSION_TOKEN=x eero auth login` exits 2 with `session comes from EEROCTL_SESSION_TOKEN; unset it to manage stored credentials`.
- [ ] `eero auth logout` signs out and removes a legacy backup if present.
- [ ] `eero auth clear` removes credentials and `config.json`.

### Output formats

- [ ] `eero network list` prints a table.
- [ ] `eero network list --output json` prints only the envelope on stdout.
- [ ] `eero network list --output list` prints one line per network.

### Core reads

- [ ] `eero network show`, `eero eero list`, `eero device list`, and `eero profile list` print data.

### Safety

- [ ] `eero eero reboot YOUR-EERO-ID` asks `Proceed with eero reboot (reboots this eero) on …?`. Answer N: exit 8.
- [ ] `eero --non-interactive eero reboot YOUR-EERO-ID` exits 8 without prompting.
- [ ] `eero profile delete YOUR-PROFILE-ID` asks you to type `DELETE`. Type anything else: exit 8.
- [ ] `eero network sqm disable` asks Y/N, with no `REBOOT` phrase and no mesh-restart warning. Answer N: exit 8.
- [ ] `eero network sqm enable` when SQM is already on prints `Already configured as requested; no change made.`
- [ ] `EEROCTL_FORCE=1 eero network list` prints `note: confirmation prompts disabled by EEROCTL_FORCE` on stderr; `--quiet` hides it.
- [ ] `eero --non-interactive network guest password set` exits 2 with `--password is required when --non-interactive is set`, without prompting.
- [ ] `eero network guest password set`, answering N at the confirmation, exits 8 and never asks for the password.

### DNS

These checks are read-only or are stopped at the prompt. Every DNS write restarts the mesh.

- [ ] `eero network dns show` shows the real mode, servers, and caching state.
- [ ] `eero network dns show --output json` contains only DNS fields.
- [ ] `eero network dns providers` lists the network's providers.
- [ ] `eero network dns mode set PROVIDER-NAME` prints the restart warning and asks for `REBOOT`. Type anything else: exit 8.
- [ ] `eero network dns mode set custom -s 192.0.2.1 -s 192.0.2.2 -s 192.0.2.3` exits 2 before prompting (more than two IPv4 servers).
- [ ] `eero --non-interactive network dns clear` exits 8 and doesn't hang.

### Help

- [ ] `eero --help`, `eero network --help`, and `eero network dns mode set --help` print clean help.
- [ ] `eero network sqm set` exits 2 with `No such command`.

### Exit codes

| Scenario | Expected code |
| --- | --- |
| Successful command | 0 |
| Invalid arguments, or an ID containing `/` that the SDK rejects | 2 |
| Not signed in | 3 |
| Action not allowed for the account's role | 4 |
| Unknown ID or name | 5 |
| Timeout | 7 |
| Confirmation required or refused | 8 |
| Eero Plus required | 11 |
| Feature unavailable, such as nightlight on an eero that isn't a Beacon | 12 |
| Client version blocked | 13 |
| API unreachable | 14 |

```bash
eero auth status --check; echo "exit $?"
eero network show --network-id YOUR-NONEXISTENT-NETWORK-ID; echo "exit $?"
eero eero show 'a/b'; echo "exit $?"
eero --non-interactive eero reboot YOUR-EERO-ID; echo "exit $?"
```

## Related pages

- [GitHub repository](https://github.com/fulviofreitas/eeroctl)
- [Changelog](https://github.com/fulviofreitas/eeroctl/blob/master/CHANGELOG.md)
- [Use with AI agents](/project/ai-agents/)
