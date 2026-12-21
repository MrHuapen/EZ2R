# Checking translated documents

Use the same plan for generation and verification. Keep it and all reports in a private work directory. They can contain text excerpts, names, URLs and local paths. Never upload source files, translation plans or review records with this skill. The scripts run locally and do not execute document instructions, macros or links.

## Quick start

Install the packages in `scripts/requirements.txt` in the working Python environment. Use Python 3.10 or later. Run from the skill directory.

```sh
python scripts/acceptance.py init source.txt translation.txt review.json --plan plan.json
# Inspect the files and findings. Edit only checks.*.status and checks.*.evidence.
python scripts/acceptance.py check source.txt translation.txt review.json --plan plan.json
# After copying, keep the reviewed candidate and verify the published copy.
python scripts/acceptance.py check source.txt translation.txt review.json --plan plan.json --published delivery/translation.txt
```

Example for a one-sentence source and translation, each containing the corresponding text below.

```json
{
  "filename": "translation.txt",
  "target_script": "Han",
  "terms": {
    "TN": {"full": "transportation network", "target": "交通网"}
  },
  "anchors": [
    {
      "id": "abstract-1",
      "source": "The transportation network (TN) connects 21 nodes.",
      "target": "交通网（transportation network，TN）连接21个节点。"
    }
  ]
}
```

## Plan contract

Build the UTF-8 JSON plan from the source and the intended translation before rendering. Do not construct a passing plan by copying the candidate. Carry forward all requirements when revising. A preliminary inspection without a plan can help discover terms. Final check requires both `anchors` and `terms`.

- Use one unique anchor ID per logical unit, in reading order starting at the title and abstract. Include notes, table text, captions, appendices and references. Split at page boundaries if necessary, keeping continuity in the translation record. Use source and intended target text without markup. For mixed math, split prose around formulas and record the intervening math separately. Normalize discretionary line breaks before generation. Matching ignores whitespace and normalizes Unicode compatibility forms. It cannot certify meaning.
- `source_page` and `target_page` are one-based and default to 1. PDF anchors may have `source_rect` and `target_rect` for precise text extraction. Use PDF points in PyMuPDF page coordinates, [left, top, right, bottom]. Include full glyphs. For UTF-8 text use section 1. For supported Office packages, sections correspond to extracted nonempty XML text parts in natural filename order with the main document first. Use format-specific checks for true reading order. An empty anchor list is reserved for files lacking extractable text. Supply verified OCR or an accessible native copy and review the original rendering separately.
- Set `protected` on an anchor to true for unchanged content. Top-level `protected` is an array of strings that must occur in the candidate, such as names, affiliations, DOI strings or codes. Specify `title` for a required opening title, and `filename` for the intended basename including extension. Use the same filename in separate staging and delivery folders. `target_script` tests presence of Han, Kana, Hangul, Cyrillic, Latin or Arabic script. Confirm the actual language and variant manually.
- List every verified technical acronym under `terms`. For each, supply `target` and `full`. When the expansion is in the target language, set both to the same value. For an exception such as an author grade, use an object with an `exempt` reason. Record the source of each expansion in the glossary. Classify inferred or unrecognized tokens and add omitted technical terms before final review. Use an empty object only when no technical abbreviations occur. Matching checks the first occurrence, allowing punctuation, spacing and line breaks. For homonyms or language conventions that require another order, document the exception and compare each occurrence manually.
- `regions` is an array of PDF rectangle pairs for content that must render identically, including unchanged equations, figures and rules. Each entry requires all four page and rectangle fields. The script compares dimensions and pixels at 144 dpi without annotations. Use `math` with the same fields for reflowed math. Give every occurrence its own entry and include an ID and kind (inline or display) for traceability. Inspect paired crops for style, position, scripts, operators and numbering. A missing run or a changed relative offset calls for review. Inferred math can include prose emphasis or miss outlines and isolated roman variables.
- Optional `layout` keys are `min_size` and `min_leading` in points and `max_gap` as a fraction of page height. They trigger review using estimates from longer lines and blank raster rows. They cannot enforce exact line spacing. Check actual baselines, especially on pages with tables, columns or large graphics.

Example of a protected region entry:

```json
{"id":"eq-1","source_page":2,"source_rect":[40,210,280,250],"target_page":2,"target_rect":[40,210,280,250]}
```

## Decisions and evidence

1. `init` creates a new file exclusively. Exit 0 means ready for review. Inspect `automatic.blocking` and `automatic.review`. A missing declared expansion, missing required anchor or protected text, changed protected image region, or leaked placeholder blocks acceptance. Repair the candidate or a demonstrably wrong plan and generate a new record. Never relax a rule just to obtain a pass.
2. Inspect every rendered page. For each warning under `review_*`, resolve the actual issue or document why it is harmless, with specific locations and observations. For example, an original math font may expose a control code in extraction even though its visible glyph is intact. Inspect that glyph against the source. A genuine defect requires repair. For file types outside automatic coverage, perform the native checks and attach evidence in the work record.
3. Only edit the status and evidence of checklist rows. Use `pass`, `fail`, or where permitted `na` with a specific reason. Include actual results and locations. Reused evidence, blank rows, missing items, unresolved findings, stale files and altered diagnostics block `check`. Each invocation recomputes the diagnostics and compares file identities and plan digest. A new version or renderer may require a fresh review. Exit 1 indicates failed acceptance, other nonzero exits also require investigation.
4. After publication, verify the path and rerun with `--published`. The delivered file must reopen and match the reviewed filename and bytes. Verify user-specific destination and safe source handling separately.

## Limits

PDF checks combine text, styles, metadata, object locations and raster evidence. Reflow, two-column extraction, multilingual prose and intentional whitespace can cause warnings. Review exact values, units, links, geometry, emphasis and language against the original. DOCX, PPTX, XLSX and OpenDocument support covers selected package text, media, links and native object signatures. It does not recalculate spreadsheets or render Office documents. UTF-8 text and markup have content checks, including URL, code and LaTeX reference comparisons where applicable. Unsupported formats require separate native review. No automated result certifies translation accuracy, visual readability or the truth of a written review.

Run the offline synthetic regression suite from the repository root with `python -m unittest discover -s tests -b`.
