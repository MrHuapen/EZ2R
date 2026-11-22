# Readable layout and safe revisions

## Reconstruction and records

Prefer matching editable source or native document objects. For PDF without source, rebuild prose regions while preserving vector mathematics and figure/table geometry. Do not overlay one translated line per source line or rasterize the whole document to hide font problems.

Track paragraph IDs, reading order, source/target text, page/column/frame bounds, style mappings, mathematical objects, protected areas and acronym first use. Record source languages, target variant and original/current filenames. Keep generation data synchronized with the accepted output.

Do not reuse another paper's coordinates, fonts or heights. Restore logical paragraphs across lines, columns and pages; retain true list items and paragraph boundaries. OCR reading order and mathematical zones need image confirmation. Some scripts have no spaces between words, so line-break recovery must respect their segmentation rather than inserting spaces everywhere.

## Paragraphs, fonts and spacing

- Flow complete target-language paragraphs or continuous frame fragments. Use script-appropriate alignment: ordinarily left for LTR, right for RTL. Avoid forced justification producing large gaps; use well-supported native justification only when it remains readable.
- Choose a consistent font/size baseline for the target script and document. There is no universal 9 pt font or 1.4 line-height. Measure with the actual fonts, shaping, width, style, spacing and text. Changes invalidate cached height estimates.
- Line height must accommodate combining marks, ascenders/descenders and complete inline formulas. Display equations need independent space. Check fractions, matrices, accents, superscripts and subscripts for clipping and collisions.
- Inspect gaps inside and between paragraphs, around equations and at column bottoms. Remove hard source-line breaks and unnecessary frame heights before adjusting spacing. When the target is shorter, reflow neighboring prose; do not use giant paragraph gaps or unusual character spacing to stretch it. When longer, do not omit content or shrink it into unreadable type.
- Preserve PDF page size/count, columns, heading hierarchy and main figure positions by default. Move nearby prose and equation explanations inside the existing layout where feasible. If the user's fixed-page requirement cannot coexist with complete readable text, prepare the actual problem page and a workable alternative; do not silently add pages or distort text.
- For naturally reflowable text or editable formats, preserve semantic structure instead of imposing source PDF-style line breaks. Check script-specific line breaking and bidirectional runs. Reordering the bytes of an RTL sentence is not layout.
- After whitespace changes compare full pages at the same scale, including prose, dense math and figures/tables where present. A placement routine returning “fits” is not visual approval.

## Adaptive readability acceptance

Treat readability as an output requirement, not a side effect of fitting text. Identify prose flow regions after excluding protected figures, tables, equations, deliberate section breaks and margins. Judge useful occupancy in these regions; a figure-heavy page or intentional whitespace is not a reason to inflate text.

When the text looks small while usable prose space remains:

1. Recover continuous paragraph flow and remove hard source-line breaks and unnecessary fixed paragraph-frame heights. Reflow adjacent paragraphs inside the page/column segment bounded by genuine protected objects.
2. Choose the body font family and role baseline deliberately. Test a modest increase in the body size before accepting the initial size as a ceiling. Do not make every paragraph a different size to occupy its old box. Figure text, footnotes and table labels are different roles and must not drive the body-size estimate.
3. Adjust baseline spacing and paragraph spacing independently. Increase leading when glyphs/formulas collide; reduce excessive paragraph gaps when prose is disconnected. Do not keep small type and spread its baselines merely to occupy an oversized source paragraph box. Avoid excessive leading and never use abnormal character/word spacing as a filler.
4. Measure the candidate with final fonts, emphasis, shaping and object extents, then render it. Accept the more readable candidate only if full text, math, table data and protected geometry survive. Do not assume that a different nominal font size has the same perceived size in another family/script.
5. Review representative prose, dense-equation and figure/table pages at the same physical scale, followed by every final page. Where the user has an accepted prior translation, compare against its reading comfort rather than copying its coordinates or fixed point sizes.

The short working record should include body font/size and baseline spacing, actual pages visually reviewed, conspicuous unused prose regions and their causes, and any candidate adjustment made. No universal blank-area percentage, point size or line-height certifies readability. A page can fail despite zero reported overflow.

Do not deliver small body text with avoidable blank bands as a satisfactory result. A renderer whose body search starts at an arbitrary small maximum and only steps downward needs a further readability pass. A statement such as “paragraph-end whitespace is a known limitation” does not resolve a fixable layout problem. Text overlapping an equation is a failure even when the equation's original vector object itself is complete. If a genuine strict-layout conflict remains, identify the actual page and offer a concrete readable alternative.

## Mathematics and figures

- Preserve symbols, mathematical font semantics, numbering and references. Do not send formulas through ordinary prose translation. Use stable, sized math objects and restore every placeholder exactly once; deliver no placeholder tokens.
- Prefer native/vector math. A crop must include its full extents without adjacent prose. When moving a formula for layout, record both positions and compare the actual object at its new location; old-coordinate checks cannot prove it survived.
- Keep figure interiors in their original language by default, including extractable vector text, legends, colors and line styles. Translate captions and external explanations. Do not use the source-language percentage inside protected figures as a prose-coverage metric.
- Font subsetting or shared resource edits can damage figures. Preserve their independent resources, or restore them after prose reconstruction if the tool requires it, and compare rendered regions. Use appropriate resolution for unavoidable raster material.

## Tables and local repairs

Tables have text, line and covering layers. A repair to one cell must protect the other layers:

1. Record text, fonts, baselines and rule coordinates. Limit removal to the intended glyphs.
2. Preserve neighboring cells, numeric signs, decimals, percentages, notes and rules. Redact all interacting cells before inserting replacements; later redactions can erase an adjacent newly inserted line.
3. Verify every symbol with actual glyph rendering. `N-1` must show its hyphen, not merely extract it.
4. Parameters such as `images=0` or `graphics=0` do not prevent a white cover/stroke from hiding a rule. Restore only affected segments at the original width/color and inspect endpoints and intersections.
5. Inspect the whole table and neighboring content after the repair. Compare numeric columns cell by cell without changing source precision or “fixing” inconsistent values.

## Revisions and checks

Start with the latest accepted data and file. If rebuilding a page from a clean source, replay all accepted terminology, acronym, punctuation and emphasis corrections. Do not accumulate hidden old text under multiple overlays. Update target spans and style maps when wording changes.

Reopen the saved file before validating. Inspect every page or equivalent document section for complete translation, continuous reading order, actual fonts/shaping, formula bounds, table integrity and figure clarity. Compare extracted text in reading order rather than raw PDF object order. Preserve initial warnings for comparison; do not hide new regressions by suppressing warnings.

For local changes compare unaffected regions in a fresh renderer/process. A changed cell being correct does not prove its neighboring rule survived. For non-PDF files verify native structure and rendering as described in language-and-formats.md.

## Bundled PDF inspection tools

`scripts/pdf_tools.py` is language-neutral and does not translate. It requires Python, PyMuPDF and Pillow (see `scripts/requirements.txt`); prefer a suitable existing host runtime and avoid unnecessary installations.

- `inspect`: page geometry, text blocks/spans, fonts/emphasis and object locations; blocks are not inferred logical paragraphs.
- `render`: all pages by default; `--pages 1,3-5` or `--rect` limits the render.
- `check`: opening/render errors, page geometry, replacement/control-character signals and optional `--expect-text`. It does not certify translation meaning, language shaping or full coverage. Page count changes are errors under the default PDF layout contract; a deliberately authorized reflow needs its own documented structural check.
- `compare`: fresh-process pixel comparison of a protected region; `--allow-rect` excludes actual intended changes, not the entire page. `--work-dir` selects a writable temporary directory.
- `rule`: coverage/thickness for a specified continuous horizontal rule. It does not discover all tables or validate intentionally broken grouped rules. Confirm genuinely thin/light source lines before changing thresholds; do not lower them merely to force a pass.

Example local checks (page numbers start at 1, coordinates are PDF points):

```text
python <skill>/scripts/pdf_tools.py compare <before.pdf> <after.pdf> --page 3 --rect <x0> <y0> <x1> <y1> --json <work/diff.json>
python <skill>/scripts/pdf_tools.py rule <translation.pdf> --page 3 --x0 <left> --x1 <right> --y <rule_y> --json <work/rule.json>
```

Use equivalent available tools when necessary, but report what was actually checked. Automated checks do not establish translation correctness or readability.
