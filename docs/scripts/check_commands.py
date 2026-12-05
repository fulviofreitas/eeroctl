"""Check the command-reference pages against the live Click tree.

Usage (from the eeroctl repo root):
    uv run python docs/scripts/check_commands.py [page ...]

With page arguments, only leaves documented on those pages are checked for
option coverage (handy while editing); the full run also checks that every
leaf has exactly one heading and that the overview lists all leaves.
"""

import glob
import os
import re
import shlex
import sys

import click

from eeroctl.main import cli

DOCS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "content", "docs", "commands")
OVERVIEW = os.path.join(DOCS, "overview.md")

ROOT_OPTS = set()
for p in cli.params:
    ROOT_OPTS.update(p.opts + p.secondary_opts)
ROOT_OPTS.update({"--help", "--version"})


def leaves(cmd, path):
    if isinstance(cmd, click.Group):
        ctx = click.Context(cmd)
        for sub in cmd.list_commands(ctx):
            yield from leaves(cmd.get_command(ctx, sub), f"{path} {sub}")
    else:
        yield path, cmd


LEAVES = dict(leaves(cli, "eero"))
problems = []


def section_of(text, path):
    """Return the body of the `### `path`` section (to the next ### or ## heading)."""
    m = re.search(r"^### `" + re.escape(path) + r"`[ \t]*$", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    n = re.search(r"^#{2,3} ", rest, re.M)
    return rest[: n.start()] if n else rest


def resolve(tokens):
    """Resolve `eero a b c ...` tokens to (leaf path, leaf cmd, remaining tokens)."""
    cmd = cli
    path = "eero"
    i = 1
    while i < len(tokens) and isinstance(cmd, click.Group):
        t = tokens[i]
        if t.startswith("-"):
            # root/group option; skip its value if it takes one
            opt = next((p for p in cmd.params if t.split("=")[0] in p.opts + p.secondary_opts), None)
            if opt is not None and not getattr(opt, "is_flag", False) and "=" not in t:
                i += 1
            i += 1
            continue
        sub = cmd.get_command(click.Context(cmd), t)
        if sub is None:
            return None, None, tokens[i:]
        cmd = sub
        path += f" {t}"
        i += 1
    return path, cmd, tokens[i:]


pages = sorted(glob.glob(os.path.join(DOCS, "**", "*.md"), recursive=True))
pages = [p for p in pages if os.path.basename(p) != "overview.md"]
only = [os.path.abspath(a) for a in sys.argv[1:]]
texts = {p: open(p).read() for p in pages}

# 1. heading coverage
heading_pages = {}
for p, t in texts.items():
    for h in re.findall(r"^### `(eero [^`]+)`[ \t]*$", t, re.M):
        heading_pages.setdefault(h, []).append(p)
if not only:
    for path in LEAVES:
        n = len(heading_pages.get(path, []))
        if n != 1:
            problems.append(f"heading: {path!r} appears on {n} pages")
    for h in heading_pages:
        if h not in LEAVES:
            problems.append(f"heading: {h!r} is not a leaf command")

# 2. per-leaf option/argument coverage, and no invented flags in tables
for path, cmd in LEAVES.items():
    for p in heading_pages.get(path, []):
        if only and os.path.abspath(p) not in only:
            continue
        sec = section_of(texts[p], path)
        valid = set(ROOT_OPTS)
        for prm in cmd.params:
            if isinstance(prm, click.Option):
                valid.update(prm.opts + prm.secondary_opts)
        for prm in cmd.params:
            if prm.name == "help":
                continue
            if isinstance(prm, click.Argument):
                name = prm.human_readable_name
                if f"`{name}`" not in sec:
                    problems.append(f"{path}: argument {name} not documented")
            else:
                for o in prm.opts + prm.secondary_opts:
                    if f"`{o}`" not in sec and not re.search(r"`[^`]*" + re.escape(o) + r"\b[^`]*`", sec):
                        problems.append(f"{path}: option {o} not documented")
        for row in re.findall(r"^\|([^|\n]*)\|", sec, re.M):
            for flag in re.findall(r"`(-{1,2}[A-Za-z0-9][A-Za-z0-9-]*)`", row):
                if flag not in valid:
                    problems.append(f"{path}: table documents nonexistent flag {flag}")
        for leftover in ("TODO", "DRAFT"):
            if leftover in sec:
                problems.append(f"{path}: contains {leftover}")

# 3. every `eero ...` line in bash blocks resolves to a leaf, and its flags exist
for p, t in texts.items():
    if only and os.path.abspath(p) not in only:
        continue
    for block in re.findall(r"```bash[^\n]*\n(.*?)```", t, re.S):
        for line in block.splitlines():
            line = line.strip()
            for seg in re.split(r"\s*(?:\||&&|;|\$\(|\)\"?)\s*", line):
                seg = seg.strip()
                if not seg.startswith("eero "):
                    continue
                try:
                    toks = shlex.split(seg)
                except ValueError:
                    toks = seg.split()
                toks = [x for x in toks if not x.startswith("#")]
                lpath, lcmd, rest = resolve(toks)
                if lpath is None:
                    problems.append(f"{os.path.relpath(p, DOCS)}: example {seg!r} does not resolve")
                    continue
                if isinstance(lcmd, click.Group):
                    if not ({"--help", "-h"} & set(toks)):
                        problems.append(f"{os.path.relpath(p, DOCS)}: example {seg!r} stops at a group")
                    continue
                valid = set(ROOT_OPTS)
                for prm in lcmd.params:
                    if isinstance(prm, click.Option):
                        valid.update(prm.opts + prm.secondary_opts)
                for x in rest:
                    if re.match(r"^--?[A-Za-z]", x):
                        f = x.split("=")[0]
                        if f not in valid:
                            problems.append(f"{os.path.relpath(p, DOCS)}: example {seg!r} uses unknown flag {f}")

# 4. overview lists every leaf exactly once
if not only:
    if not os.path.exists(OVERVIEW):
        problems.append("overview.md missing")
    else:
        ov = open(OVERVIEW).read()
        rows = re.findall(r"^\|\s*\[`(eero [^`]+)`\]\(([^)]+)\)", ov, re.M)
        listed = [r[0] for r in rows]
        for path in LEAVES:
            c = listed.count(path)
            if c != 1:
                problems.append(f"overview: {path!r} listed {c} times")
        for name, link in rows:
            if name in LEAVES:
                pg = heading_pages.get(name, [None])[0]
                if pg is None:
                    continue
                rel = os.path.relpath(pg, DOCS)[:-3]
                rel = rel[:-len("/index")] if rel.endswith("/index") else rel
                want = f"/commands/{rel}/#{name.replace(' ', '-')}"
                if link != want:
                    problems.append(f"overview: link for {name!r} is {link}, expected {want}")
            elif name not in ("eero --version", "eero --help"):
                problems.append(f"overview: {name!r} is not a leaf")
        print(f"overview rows (leaves): {sum(1 for n in listed if n in LEAVES)}")

print(f"leaves in Click tree: {len(LEAVES)}")
print(f"leaves with a heading: {sum(1 for p in LEAVES if p in heading_pages)}")
for x in problems:
    print("PROBLEM:", x)
print(f"problems: {len(problems)}")
sys.exit(1 if problems else 0)
