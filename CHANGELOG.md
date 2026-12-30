# Changelog

## 0.2.0

- Tuned for current models, which avoid "delve" and take dashes out. In a check on texts and models not used for tuning, 79% of flags landed on words a model wrote, up from 53%, and 4% of paragraphs by people got a flag, down from 21%. See "How it was tested" in the README.
- The skill now judges the finish of each paragraph first. A rough paragraph gets a light check, and a smooth, even one gets a close check.
- New pattern: §1 Explaining what the reader already sees. It is the most common tell of current models.
- New pattern: §7 Evenly finished paragraphs, for reworked text with no single loud tell.
- §2 now covers topic sentences that only announce the next point ("Several limitations deserve attention.").
- Removed "Overloaded sentences": long, tangled sentences are mostly a person's habit. "Fancy words, filler, and empty adverbs" is now weak alone for the same reason.
- Patterns are renumbered by measured strength, and there are 35. The first six now show as warnings in SARIF.
- Long files are read about 500 words at a time, so later pages get the same attention.
- A flag quotes the whole clause or sentence its fix is about. Flags on a file give the line number.

## 0.1.0

- First release. Flags AI-sounding passages without rewriting them, using 34 patterns: the 26 from Humanizer and 8 plain-style rules from unslop.
- Each flag quotes the passage, names the pattern, and gives a one-line fix. The summary counts flags per 1,000 words and says it is a style count, not a measure of who wrote the text.
- Reads LaTeX and Markdown files and judges prose only: math, citations, code, and the bibliography are skipped.
- `scripts/flags-to-sarif.py` turns the flags into a SARIF 2.1.0 log, so a SARIF viewer in VS Code draws them as squiggles on the source.
- Never changes the source. The JSON and SARIF files go to the temporary folder by default, never into a folder that syncs to Overleaf or a cloud drive.
- With an Overleaf tool that comments on an exact passage, such as `add_comment` in mcp-server-overleaf, the flags can become review comments. The skill asks first, because collaborators see them at once.
