# AI Slop Spotter

[![GitHub stars](https://img.shields.io/github/stars/yangzichao/ai-slop-spotter?style=flat)](https://github.com/yangzichao/ai-slop-spotter/stargazers) [![skills.sh installs](https://skills.sh/b/yangzichao/ai-slop-spotter)](https://skills.sh/yangzichao/ai-slop-spotter)

AI Slop Spotter shows you which passages in your draft sound AI-written and why, and leaves the text alone. It reads pasted text, Markdown, and LaTeX. It can put its flags where you write: as squiggles in VS Code, or as review comments in Overleaf. It works in Claude Code, Codex, and any other agent that supports skills.

**Text:**
> Large language models have fundamentally transformed the landscape of scientific writing. Our approach is not just a faster pipeline; it is a new way to think about reproducibility. Here's the thing: most existing tools fail silently. We introduce ReproKit, a robust, scalable, and user-friendly framework that seamlessly integrates with existing workflows, highlighting the crucial role of provenance tracking. On the 41 notebooks we tested, ReproKit caught 37 silent failures; the other four came from GPU nondeterminism we could not control. Experts agree that reproducibility is the cornerstone of modern science. That is the real contribution.

**Flags:**

1. "Large language models have fundamentally transformed the landscape of scientific writing." (§15 Inflated significance). Fix: Cut it, or open with the specific reproducibility problem your tool addresses.
2. "Our approach is not just a faster pipeline; it is a new way to think about reproducibility." (§4 Not X but Y). Fix: State what the approach does; drop the contrast and the "new way to think" claim.
3. "Here's the thing:" (§2 Staged run-up before the point). Fix: Cut it and start at "Most existing tools fail silently."
4. "a robust, scalable, and user-friendly framework" (§8 Forced triads). Fix: Say what kind of tool it is; keep only adjectives you can back with evidence.
5. "seamlessly integrates with existing workflows" (§35 Sentences that fit anyone's document). Fix: Name the tools or formats it works with, and how.
6. "highlighting the crucial role of provenance tracking" (§14 Overused AI words). Fix: Say how ReproKit tracks provenance. List words: highlighting, crucial, robust, landscape. Also §17 shallow -ing phrase.
7. "Experts agree that reproducibility is the cornerstone of modern science." (§5 Sayings that sound deep). Fix: Cut it, or cite a named source and its specific finding. Also §19 borrowed authority.
8. "That is the real contribution." (§3 One-line closers and dramatic fragments). Fix: Cut it; end on the 41-notebook result.

8 flags, 4 of them §1 to §6. These counts measure style, not who wrote the text.

The one sentence with real numbers, about the 41 notebooks, has no flag.

A rewriter replaces your sentences with its own. Flags leave the edits to you, which matters when the text carries your name, as a paper or a thesis does.

AI Slop Spotter is not an AI detector. It never says who wrote a text or gives an AI percentage, and a clean result does not mean a detector will pass the text. To rewrite instead of flag, use [Humanizer](https://github.com/blader/humanizer).

## The six strongest tells

These are the most common signs of AI writing in current models. AI Slop Spotter flags any of them on sight in smooth, even prose:

1. **Explaining what the reader already sees:** "It retries three times, so it cannot run forever."
2. **A staged run-up:** "Here's the thing." "Several limitations deserve attention."
3. **One-line closers:** "Let that sink in."
4. **Not X but Y:** "It's not just a feature, it's a shift."
5. **Sayings that sound deep:** "At its core, what really matters is..."
6. **Arguing with no one:** "I'm not saying X, but..."

AI Slop Spotter checks for [35 patterns](#the-35-patterns) in all.

## Installation

Once installed, run it with `/ai-slop-spotter`.

### Claude Code

```text
/plugin marketplace add yangzichao/ai-slop-spotter
/plugin install ai-slop-spotter@ai-slop-spotter
```

On older Claude Code versions, run `npx skills add yangzichao/ai-slop-spotter --global --agent claude-code`.

### Codex

```bash
npx skills add yangzichao/ai-slop-spotter --global --agent codex
```

### pi

```bash
pi install git:github.com/yangzichao/ai-slop-spotter
```

### Claude.ai and Claude Desktop

Download this repository as a ZIP (**Code → Download ZIP**) and upload it as a skill in Settings.

### Other agents

```bash
npx skills add yangzichao/ai-slop-spotter --global --agent '*'
```

This installs AI Slop Spotter for every agent the Skills CLI supports. Omit `--global` in any command above to install it only in the current project. For an agent the Skills CLI does not cover, copy this folder into its skill folder.

## Usage

Call the skill directly:

```
/ai-slop-spotter

[paste your text here]
```

Or ask in plain language:

```
Which parts of this sound like AI? [your text]
```

To check a file, pass its path:

```
Flag the AI tells in paper/intro.tex
```

AI Slop Spotter reads the whole file and judges prose only. In LaTeX it skips the preamble, math, citations, labels, figure bodies, code, and the bibliography. In Markdown it skips code, frontmatter, and link targets.

### See the flags in VS Code

Ask for a SARIF file:

```
Flag the AI tells in paper/intro.tex and give me a SARIF file
```

The skill writes the flags to a JSON file and runs `scripts/flags-to-sarif.py`, which finds each quoted passage in your file and writes a SARIF 2.1.0 log. Both files go to your temporary folder by default, never into a folder that syncs to Overleaf or a cloud drive, and the skill gives you their paths. Open that log with Microsoft's [SARIF Viewer](https://marketplace.visualstudio.com/items?itemName=MS-SarifVSCode.sarif-viewer) extension (`MS-SarifVSCode.sarif-viewer`), and each flag appears as a squiggle on your source and as a row in the Problems panel. The six strongest tells show as warnings; the rest show as notes.

The script needs Python 3 and nothing else. You can also run it yourself:

```bash
python3 scripts/flags-to-sarif.py --source paper/intro.tex --flags flags.json --out intro.sarif
```

### Comment in Overleaf

With an Overleaf tool that comments on an exact passage, such as `add_comment` in [mcp-server-overleaf](https://github.com/yangzichao/mcp-server-overleaf) with its session cookie set up, ask:

```
Flag the AI tells in intro.tex in my Overleaf project and add them as comments
```

Each flag becomes a review comment on its passage. Collaborators see the comments at once, so the skill asks before it posts them. Without such a tool, it gives you the list instead and never writes markers into your source.

## How it works

A language model writes whatever is most likely to come next, so by default it makes the choice that fits the widest range of readers and subjects. A person chooses for one reader and one subject. Every tell AI Slop Spotter looks for is a form of that default choice: a sentence that signals importance instead of adding a fact, rhythm or formatting applied by rule, an ordinary fact dressed as a pivotal one, text left over from the chat, or prose padded with words that say nothing.

> "LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely result that applies to the widest variety of cases."
> Wikipedia, ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

AI Slop Spotter first judges the finish of each paragraph. A rough paragraph, with a slip, an aside, or a lopsided sentence, gets a light check. A smooth, even one gets a close check, because that is where the quiet tells sit. It marks every tell it finds. Then it drops each mark a careful human editor would keep, because strong human writing trips a few patterns too. What survives becomes a flag: the exact passage, the pattern, and a one-line fix. The summary gives the number of flags per 1,000 words, which measures style, not authorship.

## How it was tested

Version 0.2.0 was tuned on economics papers and engineering posts written before November 2022. A model then polished each passage, rewrote it, or wrote it up again from notes, so every flag can be checked: did it land on the writer's words or on the model's?

The final check used 30 texts and three models that played no part in the tuning:

| Claude Opus 5.6 running the skill | 0.1.0 | 0.2.0 |
|---|---|---|
| Flags that land on words a model wrote | 53% | 79% |
| Paragraphs with a flag: written by a person | 21% | 4% |
| Paragraphs with a flag: polished by a model | 23% | 31% |
| Paragraphs with a flag: rewritten by a model | 32% | 50% |
| Paragraphs with a flag: written up from notes by a model | 58% | 80% |
| Paragraphs with a flag: written entirely by a model | 61% | 85% |

The goal is better writing, not catching every use of AI. Text that a model lightly polished and that reads well should get no flag, and most of it gets none. The model that runs the skill matters. In a smaller check, Claude Sonnet 5.6 improved about as much, but with Claude Haiku 5.5 only a third of the flags landed on a model's words. Use a larger model.

## The 35 patterns

Patterns are numbered from strongest to weakest. The first six earn a flag on one sighting in smooth, even prose. A pattern marked *weak alone* earns one only when other tells appear in the same passage, because a careful writer may use any one of them on purpose.

### A. Staging instead of stating

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 1 | **Explaining what the reader already sees** | "It retries three times, so it cannot run forever"; "That speed matters because..." | Cut the addition; keep a consequence the reader could not work out |
| 2 | **Staged run-up before the point** | "Let's dive in", "Honestly? It depends...", "Several limitations deserve attention." | Remove the run-up and state the point |
| 3 | **One-line closers and dramatic fragments** | "That is the real win." after every section; "No prior. No nostalgia." | Cut the closer; merge fragments into a specific claim |
| 4 | **Not X but Y** | "It's not just X, it's Y", "This doesn't mean X. It means Y." | State the point directly |
| 5 | **Sayings that sound deep** | "At its core, what matters is...", "Symmetry is the language of trust" | Replace the saying with the specific claim |
| 6 | **Arguing with no one** | "This isn't mainly about...", "A tempting approach would be..." | Remove the unraised objection or fake option |

### B. Rhythm by rule

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 7 | **Evenly finished paragraphs** | Every sentence complete, mid-length, and neatly joined, with no rough edge | Put back the writer's own wording, order, or detail |
| 8 | **Forced triads** | "innovation, inspiration, and insights" | Use the number of items the meaning needs |
| 9 | **Repeated sentence openings** | "She noted... She noted... She filed..." | Merge the sentences or change the subject |
| 10 | **Dashes as the universal connector** (*weak alone*) | "institutions—not the people—yet this continues—" | Use periods, commas, colons, or parentheses |
| 11 | **Stacked qualifiers** (*weak alone*) | "could potentially possibly be argued" | Keep only qualifiers the source supports |
| 12 | **Hyphenated pairs everywhere** (*weak alone*) | "the report is high-quality" | Keep the hyphen before the noun |
| 13 | **Passive voice and missing subjects** (*weak alone*) | "No configuration file needed" | Name the actor when that makes the action clearer |

### C. Inflation and borrowed authority

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 14 | **Overused AI words** | "delve... testament... landscape... showcasing" | Use plain words |
| 15 | **Inflated significance** | "marking a pivotal moment", "The future looks bright" | Keep the fact; end on the last concrete fact |
| 16 | **Vague connection or association** | "associated with the leadership of" | Name the relationship if you know it |
| 17 | **Shallow -ing phrases** | "symbolizing... reflecting... showcasing..." | Keep only what the source supports |
| 18 | **Sales language** | "nestled within the breathtaking region" | State what the thing is |
| 19 | **Borrowed authority** | "Experts believe...", "cited in NYT, BBC, FT, and The Hindu" | Name a real source and what it said, or cut |
| 20 | **Avoiding is, are, and has** | "serves as... features... boasts" | "is... has" |

### D. Formatting by rule

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 21 | **Bold as decoration** | "**OKRs**, **KPIs**"; "**Performance:** Performance improved" | Remove the bold; turn a labeled list into prose |
| 22 | **Decorative headings** | "🚀 Launch Phase:", "The decision, on one screen" | Remove emojis and arrows; name what the section holds |
| 23 | **Curly quotation marks** (*weak alone*) | `said “the project”` | `said "the project"` |

### E. Leftovers from the chat and the draft

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 24 | **Chatbot residue** | "Great question! ... I hope this helps!" | Remove the wrapper and keep the content |
| 25 | **Knowledge-limit disclaimers and guesses** | "While details are limited in available sources, it appears..." | State what the source does not show, or cut |
| 26 | **A heading repeated in the first sentence** | "## Performance" + "Speed matters." | Let the heading do the work |
| 27 | **Writing about the document instead of its subject** | "This function was added to replace...", "The table below compares..." | Describe the subject |

### F. Writing for the wrong reader

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 28 | **Re-explaining what the reader knows** | A reply that walks through the diagnosis before the decision | Lead with the decision |

### G. Plain style

| # | Pattern | Example | Fix |
|---|---------|---------|-----|
| 29 | **Fancy words, filler, and empty adverbs** (*weak alone*) | "utilize", "it is important to note that", "significantly faster" | Plain words; give the number |
| 30 | **Metaphor nouns and figurative verbs** | "a substrate for collaboration", "unlock new value" | Name the literal thing |
| 31 | **Rotating synonyms** | "the tool... the platform... the solution" | Pick one name and repeat it |
| 32 | **False ranges** | "from startups to the human genome" | List the items, or name the scale |
| 33 | **Drumroll colons** (*weak alone*) | "The answer is simple: caching." | Put the point in the sentence |
| 34 | **Telegraphic notes** | "Config → load → validate, no retries" in body prose | Write whole sentences; spell out arrows |
| 35 | **Sentences that fit anyone's document** | "offers flexibility and scalability" | Name the mechanism or the number |

## Sources

- [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) is the source for the pattern list.
- [WikiProject AI Cleanup](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup) maintains the page.
- [Humanizer](https://github.com/blader/humanizer) by Siqi Chen is where most of patterns 2 to 28 and their examples come from.
- Patterns 29 to 35 come from the plain-style rules of `unslop` in Lauren Tan's pstack.
- El Attar, Dönmez, Maurer, and Falenska, ["A Systematic Analysis of Linguistic Features in AI-Generated English Text Detection Across Domains and Models"](https://arxiv.org/abs/2606.04177) (2026) is the source for the caution that most signals change with the model and the text type.

## Version history

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT

If AI Slop Spotter helps you, a star helps other people find it.
