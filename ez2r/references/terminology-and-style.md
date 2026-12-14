# Terminology, abbreviations and emphasis across languages

## Working glossary

Create a glossary for the current document and source/target pair, rather than assuming an English–Chinese or power-engineering dictionary. A useful entry is:

```json
{
  "source_language": "en",
  "target_language": "zh-Hans",
  "source_term": "Reinforcement Learning from Human Feedback",
  "target_term": "人类反馈强化学习",
  "abbreviation": "RLHF",
  "first_use": "p005-par003",
  "first_use_text": "人类反馈强化学习（Reinforcement Learning from Human Feedback，RLHF）",
  "later_use": "RLHF",
  "kind": "technical_abbreviation",
  "evidence": "Definition in the source or a verified primary source"
}
```

Use neutral `source_term` / `target_term` fields, not a target-specific field such as `canonical_zh`. The example is one language pair only. Keep concepts consistent while distinguishing different meanings of the same abbreviation. Resolve material ambiguity from context before asking the user.

## Acronyms and proper names

1. At first use of an ordinary technical abbreviation, give the natural target-language term and verified full expansion, then the abbreviation. If the expansion is already in the target language, define it once without duplicating the same words. For English output, `optimal power flow (OPF)` is sufficient; avoid `optimal power flow (Optimal Power Flow, OPF)`.
2. Determine first use in reading order, including an abstract if present. Do not mechanically expand author membership labels, variables, units, figure interiors or bibliography entries. Define abstract and body separately only when the user or publication convention calls for that.
3. Keep named methods, models, frameworks, datasets and tools recognizable in their original forms, e.g. `Grid Agent`, `M-Agent`, `SINDy`, `LoRA` and `GPT-4`. Explain an attested name at first use when helpful. Do not invent an acronym expansion, translate a version number or force a framework name into a generic noun.
4. Context controls terminology. `PV` can identify a bus type or photovoltaics. `task contract` in code synthesis can mean a modeling/task specification rather than a legal contract. `target function` can refer to a function to complete or an optimization objective. A transformer architecture is distinct from an electrical transformer. Apply the correct concept in the target language; do not transfer a previous paper's wording blindly.
5. Preserve author names, formal organization/venue names, DOI/URL strings, grant numbers, identifiers, years and page ranges. Reference titles can be translated for reading, but the reference identity must remain checkable. Preserve each entry's actual source emphasis instead of assuming every venue is italic.
6. Retaining names is not permission to leave ordinary source-language prose untranslated. Code identifiers and executable prompt examples may need separate handling; follow the document's protected regions and the user's scope.

## Author names, affiliations, and grades

- Copy every author name verbatim, including its original script, spelling, diacritics, initials, and name order. Preserve the byline order and each superscript or footnote linking an author to an affiliation.
- Copy each structured author affiliation as written in the source, including department, laboratory, school, university, company, and any address on the affiliation line. Keep source-language names verbatim even when a conventional translation exists. Use the source’s supplied wording for bilingual or multilingual affiliations. Preserve email addresses and identifiers.
- In author biographies and correspondence notes, translate the surrounding narrative and labels and copy personal and institutional names verbatim. Preserve society membership grades such as `Graduate Student Member, IEEE`, `Member, IEEE`, `Senior Member, IEEE`, and `Fellow, IEEE` in their original wording, order, and emphasis. Do not expand IEEE inside these labels. Match the emphasis of each field independently.
- Verify these fields against the source in the title block, affiliation footnotes, and author information at the end of the paper. For example, copy `New York University Tandon School of Engineering` verbatim in a Chinese translation.

## Style mapping

Map a source semantic span to its translated counterpart, not to the same character offsets:

```json
{
  "id": "p003-par007",
  "source_span": "Environmental perception and interaction",
  "target_span": "環境の認識と相互作用",
  "source_style": {"bold": true, "italic": false},
  "target_style": {"bold": true, "italic": false}
}
```

- Preserve partial and whole-paragraph emphasis, including bold italics, with a suitable target-script font family. Keep the source distinctions between bold, italic and regular headings. Recompute span mappings after wording changes.
- Math italic/bold can encode variables, vectors or matrices. Preserve its mathematical meaning, subscripts, superscripts and accents; do not treat it as ordinary prose emphasis.
- Font declarations express intent, not proof. Verify the actual embedded/displayed face, glyph coverage and overhangs. Do not substitute an unrelated typeface for an unavailable bold or italic face. Check target-script shaping and supported emphasis before composing the full document.
- Check `−`, `-`, `±`, Greek letters, accents, combining marks and numeral forms. An extractable character may still be invisible. Preserve a visible hyphen in `N-1`, and do not change a mathematical minus into an unrelated dash.

## Punctuation, quotations and numeric content

Use paired quotation marks and punctuation natural to the target language while preserving complete quoted meaning. Source extraction may turn a closing double quote into two single quotes; repair the quotation context, not every apostrophe in the document. Chinese output may use `“……”`, Japanese `「……」`, French suitable guillemets, and RTL output correctly ordered paired marks. Names, primes, contractions and diacritics can contain meaningful apostrophes.

Preserve numerical values, units, precision, signs, percentages and citation anchors. Do not silently localize decimal/grouping separators in ways that change meaning. Preserve formulas and identifiers even when they mix a different writing direction with the prose. Do not add terminal punctuation to an equation as if it were a mathematical operator.

Record source contradictions separately; do not silently correct conflicting table/body counts or swap mismatched source figure captions. A faithful translation can preserve an author's claim without independently endorsing it.
