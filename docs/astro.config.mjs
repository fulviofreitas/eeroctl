// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLlmsTxt from 'starlight-llms-txt';

// https://astro.build/config
export default defineConfig({
	// Served from the root of the Cloudflare Pages domain, so no `base`.
	site: 'https://eeroctl-docs.pages.dev',
	integrations: [
		starlight({
			title: 'eeroctl',
			description:
				'eeroctl is an unofficial command-line interface for Eero mesh Wi-Fi networks: sign in, list networks, devices, and eeros, change settings with confirmation prompts, and script everything with JSON output and fixed exit codes.',
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/fulviofreitas/eeroctl' },
			],
			editLink: {
				baseUrl: 'https://github.com/fulviofreitas/eeroctl/edit/master/docs/',
			},
			// Pagefind full-text search is built into Starlight; stated explicitly.
			pagefind: true,
			lastUpdated: false,
			logo: { src: './src/assets/logo.svg', alt: '', replacesTitle: false },
			favicon: '/favicon.svg',
			titleDelimiter: '·',
			head: [{ tag: 'meta', attrs: { name: 'theme-color', content: '#0a0d12' } }],
			customCss: ['./src/styles/theme.css', './src/styles/site.css', './src/styles/reference.css'],
			components: {
				Hero: './src/components/Hero.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
			},
			expressiveCode: {
				themes: ['github-dark-default', 'github-light-default'],
				styleOverrides: {
					borderRadius: '0.65rem',
					borderColor: 'var(--ea-border-strong)',
					codeFontFamily: "'JetBrains Mono Variable', ui-monospace, SFMono-Regular, Menlo, monospace",
					codeFontSize: '0.8125rem',
					codeLineHeight: '1.7',
					uiFontFamily: "'Inter Variable', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
					codePaddingBlock: '0.9rem',
					codePaddingInline: '1.1rem',
					frames: {
						shadowColor: 'transparent',
						editorActiveTabIndicatorTopColor: 'transparent',
						editorActiveTabIndicatorBottomColor: 'var(--sl-color-accent)',
					},
				},
			},
			plugins: [
				// Machine-readable docs for AI agents: /llms.txt, /llms-full.txt, /llms-small.txt
				// and one file per custom set under /_llms-txt/.
				starlightLlmsTxt({
					projectName: 'eeroctl',
					description:
						'eeroctl is an unofficial Python command-line interface for Eero mesh Wi-Fi networks, built on the eero-api SDK. Commands follow `eero <noun> <verb>` (for example `eero network list`); `eero` and `eeroctl` are the same program.',
					details:
						'- Install with `pip install eeroctl`, `uv tool install eeroctl`, `pipx install eeroctl`, or `brew install fulviofreitas/eeroctl/eeroctl`. Requires Python 3.12 or later.\n- Put global options right after `eero`, for example `eero --output json --non-interactive network list`. `--output` takes `table|list|json|yaml|text`; JSON and YAML output use the envelope `{"schema": ..., "data": ..., "meta": ...}`. Some commands honor only some formats; each command page says which.\n- Exit codes are fixed: 0 success, 2 usage error, 3 authentication required, 8 confirmation required (pass `--force`). See the exit codes reference.\n- Some writes restart every eero in the mesh (DNS, DHCP, and several security settings). They ask you to type REBOOT. Read the network settings guide before you automate writes.\n- For automation, pass `--non-interactive` so a command fails instead of prompting, and set `EEROCTL_SESSION_TOKEN` to supply a session without a stored login.',
					customSets: [
						{
							label: 'Guides',
							description: 'Task-oriented guides and recipes built from real eeroctl commands.',
							paths: ['getting-started/**', 'installation', 'configure/**', 'guides/**'],
						},
						{
							label: 'Command reference',
							description:
								'Every eeroctl command with its synopsis, options, defaults, tags, exit codes, and examples.',
							paths: ['commands/**', 'reference/**'],
						},
					],
					promote: ['index*', 'getting-started/**', 'installation'],
					demote: ['project/**'],
				}),
			],
			sidebar: [
				{
					label: 'Start here',
					items: [
						{ label: 'Introduction', slug: 'getting-started/introduction' },
						{ label: 'Installation', slug: 'installation' },
						{ label: 'Quick start', slug: 'getting-started/quick-start' },
					],
				},
				{
					label: 'Configure',
					items: [
						{ label: 'Authentication', slug: 'configure/authentication' },
						{ label: 'Credentials and config files', slug: 'configure/credentials' },
						{ label: 'Environment variables', slug: 'configure/environment-variables' },
						{ label: 'Global options and output', slug: 'configure/global-options' },
					],
				},
				{
					label: 'Guides',
					items: [
						{ label: 'Networks', slug: 'guides/networks' },
						{ label: 'Devices', slug: 'guides/devices' },
						{ label: 'Eero nodes', slug: 'guides/eeros' },
						{ label: 'Profiles and schedules', slug: 'guides/profiles-and-schedules' },
						{ label: 'Network settings', slug: 'guides/network-settings' },
						{ label: 'Confirmations and safety', slug: 'guides/safety' },
						{ label: 'Usage and activity', slug: 'guides/usage-and-activity' },
						{ label: 'Diagnostics', slug: 'guides/diagnostics' },
						{ label: 'Scripting and automation', slug: 'guides/scripting' },
						{ label: 'Recipes', slug: 'guides/recipes' },
					],
				},
				{
					label: 'Commands',
					collapsed: true,
					items: [
						{ label: 'Overview', slug: 'commands/overview' },
						{ label: 'auth', slug: 'commands/auth' },
						{ label: 'account', slug: 'commands/account' },
						{
							label: 'network',
							collapsed: true,
							items: [{ autogenerate: { directory: 'commands/network' } }],
						},
						{ label: 'eero', slug: 'commands/eero' },
						{ label: 'device', slug: 'commands/device' },
						{ label: 'profile', slug: 'commands/profile' },
						{ label: 'activity', slug: 'commands/activity' },
						{ label: 'troubleshoot', slug: 'commands/troubleshoot' },
						{ label: 'completion', slug: 'commands/completion' },
					],
				},
				{
					label: 'Reference',
					items: [
						{ label: 'Exit codes', slug: 'reference/exit-codes' },
						{ label: 'Environment variables', slug: 'reference/environment-variables' },
						{ label: 'Output formats', slug: 'reference/output-formats' },
					],
				},
				{
					label: 'Help',
					collapsed: true,
					items: [
						{ label: 'FAQ', slug: 'faq' },
						{ label: 'Troubleshooting', slug: 'troubleshooting' },
					],
				},
				{
					label: 'Project',
					collapsed: true,
					items: [
						{ label: 'Migration guide', slug: 'project/migration' },
						{ label: 'Contributing', slug: 'project/contributing' },
						{ label: 'Use with AI agents', slug: 'project/ai-agents' },
						{
							label: 'Changelog',
							link: 'https://github.com/fulviofreitas/eeroctl/blob/master/CHANGELOG.md',
							attrs: { target: '_blank', rel: 'noopener' },
						},
					],
				},
			],
		}),
	],
});
