# Changelog

## 0.1.0

- First release. Flags AI-sounding passages without rewriting them, using 34 patterns: the 26 from Humanizer and 8 plain-style rules from unslop.
- Each flag quotes the passage, names the pattern, and gives a one-line fix. The summary counts flags per 1,000 words and says it is a style count, not a measure of who wrote the text.
- Reads LaTeX and Markdown files and judges prose only: math, citations, code, and the bibliography are skipped.
- `scripts/flags-to-sarif.py` turns the flags into a SARIF 2.1.0 log, so a SARIF viewer in VS Code draws them as squiggles on the source.
- Never changes the source. The JSON and SARIF files go to the temporary folder by default, never into a folder that syncs to Overleaf or a cloud drive.
- With an Overleaf tool that comments on an exact passage, such as `add_comment` in mcp-server-overleaf, the flags can become review comments. The skill asks first, because collaborators see them at once.
