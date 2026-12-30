---
title: Use with AI agents
description: Machine-readable versions of the eeroctl docs for AI coding assistants and agents, which file to load for which task, and the rules an agent should follow when it runs eeroctl against a real network.
---

This site publishes its content as plain-text files that follow the [llms.txt](https://llmstxt.org/) convention, so you can give an AI assistant or agent accurate, current eeroctl documentation instead of relying on what it learned in training.

## Choose a file

| File | Contents | Use it when |
| --- | --- | --- |
| [`/llms.txt`](/llms.txt) | A short index: what eeroctl is, key facts, and links to the other files. | The agent can fetch more files on its own, or you want the smallest starting point. |
| [`/llms-full.txt`](/llms-full.txt) | Every page on the site, in full. | You want complete context and have room for it. |
| [`/llms-small.txt`](/llms-small.txt) | Every page, with non-essential content removed. | You want broad coverage in a smaller context window. |
| [`/_llms-txt/guides.txt`](/_llms-txt/guides.txt) | Getting started, installation, configuration, and the task guides and recipes. | The agent needs to plan a task, such as scripting a health check. |
| [`/_llms-txt/command-reference.txt`](/_llms-txt/command-reference.txt) | Every command with its synopsis, options, defaults, and tags, plus the exit code, environment variable, and output format references. | The agent needs exact command syntax or exit codes. |

For most coding tasks, load `/_llms-txt/command-reference.txt` together with the [Scripting and automation](/guides/scripting/) guide. The [Project](/project/migration/) pages are de-emphasized in the combined files.

### Give a file to your assistant

- **Chat assistants:** paste the URL, for example `https://eeroctl-docs.pages.dev/llms-full.txt`, or download the file and attach it.
- **Coding agents:** add the URL to the agent's documentation or context settings, or tell it to fetch the file before it works on eeroctl.
- **Your own agent:** fetch the file at startup and include it in the system prompt or retrieval index.

## Rules for agents that run eeroctl

If an agent runs eeroctl commands, rather than only writing code, it acts on a real home network. Give it these rules.

1. **Ask for structured output.** Pass `--output json` and read `data` from the envelope. Check `schema` before relying on specific fields. Don't parse table output.
2. **Never wait for a prompt.** Pass `--non-interactive` directly after `eero`. A command that needs confirmation then exits with code 8 and changes nothing, instead of hanging.
3. **Branch on exit codes, not on text.** 0 is success, 2 is a usage error (fix the command; don't retry), 3 means sign-in is needed, 5 means not found, 8 means confirmation was needed, and 7 or 14 can be retried later. See [Exit codes](/reference/exit-codes/).
4. **Read before you write.** Run the setting's `show` command first, and the read command named in any unverified-write note or in `meta.warnings` afterwards.
5. **Never pass `--force` to a write that restarts the mesh without a person's explicit approval.** These writes take every device on the network offline for several minutes. They're listed in [Commands that restart the mesh](/guides/network-settings/#commands-that-restart-the-mesh) and tagged <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> in the command reference. Never set `EEROCTL_FORCE`.
6. **Ask before other confirmed writes.** Exit code 8 means a person should decide. Show them the command and what it does, and add `--force` only after they agree.
7. **Use IDs, not names.** Get IDs from `--output json` and pass them to later commands, so a renamed or duplicated name can't change the target.
8. **Keep secrets out of output.** JSON and YAML generally aren't redacted and can contain passwords and tokens; only [some commands mask passwords, tokens, and secrets](/reference/output-formats/#redaction). Don't echo them back to the user or into logs. Supply sessions with `EEROCTL_SESSION_TOKEN` from a secret store, never inline in a command.
9. **Put global options right after `eero`.** `--non-interactive`, `--quiet`, and `--debug` exist only there. See [Where options can go](/configure/global-options/#where-options-can-go).

A safe read looks like this:

```bash
eero --non-interactive --output json network show
```

A write that a person has approved looks like this:

```bash
eero --non-interactive --output json device pause YOUR-DEVICE-ID --force
```

## Related pages

- [Scripting and automation](/guides/scripting/)
- [Confirmations and safety](/guides/safety/)
- [Output formats](/reference/output-formats/)
