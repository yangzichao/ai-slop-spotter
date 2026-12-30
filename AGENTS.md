# Guide for agents

This file explains how to change AI Slop Spotter without breaking its package or prompt.

## What this repo contains

AI Slop Spotter is an agent skill written in Markdown, plus one Python script. `SKILL.md` is the prompt that agents read. The repo has no build step.

Keep the skill portable. Do not write instructions that limit it to one or two agent tools.

## Key files

- `SKILL.md` is the source of truth and the repo's only skill file. It contains portable YAML metadata, the workflow, and 35 numbered patterns grouped in seven sections and ordered by strength.
- `references/a-staging.md` to `references/g-plain-style.md` hold each section's full trigger lists and before/after examples. `references/flags-json.md` gives the flags file shape.
- `scripts/flags-to-sarif.py` turns a flags file into a SARIF 2.1.0 log. It uses only the Python standard library.
- `tests/test-flags-to-sarif.py` checks the script against `tests/fixtures/`.
- `README.md` explains installation, use, and patterns.
- `CHANGELOG.md` holds the release notes, newest first. Old notes keep the pattern numbers their release used.
- `.claude-plugin/plugin.json` describes the Claude plugin and points its skill loader at the root `SKILL.md`.
- `.claude-plugin/marketplace.json` lets users add this repo as a Claude marketplace.
- `.cursor-plugin/plugin.json` describes the Cursor plugin. Omit a `skills` path so Cursor loads the root `SKILL.md`.
- `package.json` makes the repo a pi package. Its `pi.skills` entry points at the repo root. Do not add a `version` field; pi installs from git.
- `agents/openai.yaml` holds the display name, short description, and default prompt for OpenAI-compatible agents.
- `scripts/validate-package.py` checks package files and shared values.

## Rules for changes

Keep `SKILL.md` and `README.md` in sync.

- **Flags, not rewrites:** The skill must never change the user's text. A fix is one line that says what to change.
- **Quality first:** A flag is right when acting on it makes the text better and loses no fact. Who wrote the text does not matter.
- **Not a detector:** Never add an AI percentage, an authorship verdict, or a claim that the output passes AI detectors.
- **Patterns:** Patterns are numbered from 1 without gaps, strongest first. A new tell earns a pattern only when no existing pattern already implies it; prefer folding it into an existing pattern. If you add, remove, or renumber a pattern, update the README tables, the README section title, every §reference, `PATTERN_COUNT` in `scripts/flags-to-sarif.py`, and `tests/fixtures/sample-flags.json`. The validator derives the count from the headings and checks the rest.
- **Version:** Keep the same version in `SKILL.md` under `metadata.version`, the first `CHANGELOG.md` heading, `.claude-plugin/plugin.json`, and `.cursor-plugin/plugin.json`. Do not add a top-level `version` field to the skill.
- **Compatibility:** Keep install and use instructions neutral across agents. Names such as Claude Code, Cursor, and Codex are examples, not limits.
- **Description:** The plugin manifests use the first sentence of the `SKILL.md` description.
- **Length:** Every word of `SKILL.md` is read on each use. The validator caps it at 5,500 words; a change that adds words should earn them.
- **History:** Add a short `CHANGELOG.md` note for any behavior change or non-obvious fix.
- **Checks:** Before publishing, run `python3 scripts/validate-package.py`, `python3 tests/test-flags-to-sarif.py`, `npx skills add . --list`, and `claude plugin validate .`.

## Writing style

Use Plain Language in code comments, prompts, documentation, descriptions, validation messages, and progress reports.

- Lead with the main point.
- Use common words and active voice.
- Keep sentences and paragraphs short.
- Use one term for the same item.
- Use `must` for requirements.
- Use headings, lists, and tables when they help the reader.
- Remove repeated or unnecessary words.
- Limit acronyms and explain technical terms.
- Avoid double negatives.
- Keep exact identifiers, commands, paths, schema fields, quotations, watched phrases, and behavior-bearing examples.
- Keep the full technical meaning.

## Editing the skill

- Keep the YAML metadata valid.
- Treat the prompt below the metadata as the product.
- Prefer a short, clear instruction over another exception or repeated explanation.
