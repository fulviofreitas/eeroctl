# eeroctl documentation site

Source of [eeroctl-docs.pages.dev](https://eeroctl-docs.pages.dev/), built with
[Astro](https://astro.build/) and [Starlight](https://starlight.astro.build/) and deployed to
Cloudflare Pages by [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml) on every
push to `master`.

## Develop

Requires Node `>=22.23.4` (see `engines` in `package.json`).

```bash
cd docs
npm ci
npm run dev       # http://localhost:4321
npm run build     # static output in docs/dist/ (includes the Pagefind index and llms*.txt)
npm run preview   # serve docs/dist/ locally
```

## Layout

| Path | Contents |
|------|----------|
| `astro.config.mjs` | Site config, the explicit sidebar, and the `llms.txt` plugin options |
| `src/content/docs/` | Pages (Markdown/MDX); the file path is the URL |
| `src/content/docs/commands/` | Command reference, one page per command group |
| `src/content/docs/commands/network/` | One page per `eero network` subgroup |
| `src/components/` | Home page hero, install strip, feature grid, and content wrapper |
| `src/styles/` | Design tokens (`theme.css`), site styles, and reference/tag styles |
| `scripts/check_commands.py` | Checks the command pages against the live Click tree |
| `public/` | Static files copied as-is |

## Writing rules

- Every documented command, option, default, environment variable, and exit code must exist in
  `src/eeroctl/`. When the code and these pages disagree, the code wins.
- Each command section mirrors `eero <command> --help`. When you add, rename, or change a command
  or option, update its section in the same pull request, then run the checker from the repo
  root:

  ```bash
  uv run python docs/scripts/check_commands.py
  ```

- Tag commands with `<span class="api-tag api-tag--VARIANT">label</span>`: `write`,
  `reboot` (labeled "restarts mesh"), `confirm`, and `deprecated`. Derive them from
  `WRITE_SPECS` in `src/eeroctl/safety.py`.
- Use placeholders only: `you@example.com`, `+15555550100`, `YOUR-NETWORK-ID` (hyphens, not
  underscores), MACs `00:00:5e:00:53:xx`, IPs `192.0.2.x` and `2001:db8::`.
- Internal links are root-relative with a trailing slash, for example `/guides/networks/`.
- Follow the Google developer documentation style guide.
