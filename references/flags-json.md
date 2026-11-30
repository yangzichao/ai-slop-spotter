# Flags JSON

Step 6 writes the flags to a JSON file in this shape. `scripts/flags-to-sarif.py` reads it.

```json
{
  "flags": [
    {
      "quote": "It's not just a feature; it's a whole new way to collaborate.",
      "pattern": 1,
      "name": "Not X but Y",
      "fix": "State what the feature does."
    }
  ]
}
```

- `flags`: the flags in the order their passages appear in the source.
- `quote`: the exact source text, markup included. Line breaks and runs of spaces may differ from the source; the script matches any whitespace run to any other.
- `pattern`: the pattern number, 1 to 34.
- `name`: the pattern name as SKILL.md gives it.
- `fix`: the one-line fix.

Write the strings as JSON: escape `"` as `\"` and `\` as `\\`. A LaTeX quote such as `\emph{key}` becomes `"\\emph{key}"`.
