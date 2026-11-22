# Language selection and supported document workflows

## Target language examples

The request's own instructions determine the target. Source language detection is a separate decision. These examples illustrate the rules rather than define a fixed list of supported languages.

| User's instruction | Source content | Target |
| --- | --- | --- |
| “请用 EZ2R 翻译这份文件” | Japanese | Simplified Chinese |
| “請翻譯這份文件” | English | Traditional Chinese |
| “Translate this paper with EZ2R.” | Arabic | English |
| “日本語でこの文書を読めるように翻訳してください。” | German | Japanese |
| “ترجم هذا المستند باستخدام EZ2R.” | French | Arabic |
| “Traduis ce document avec EZ2R.” | Korean | French |
| “请把这篇论文翻译成德语。” | English | German, overriding the Chinese request language |
| “Translate this PDF into Traditional Chinese.” | Spanish | Traditional Chinese, overriding English |
| “请翻译下面这份文件。标题是 ‘A study of power systems’。” | English | Chinese; the quoted title does not change it |
| “请翻译成英语和日语，各保存一份。” | Chinese | Two complete outputs, English and Japanese |
| Only a path or “EZ2R”, with no established language | Unknown | Ask for the target language; do not assume Chinese |

When a user continues an ongoing translation, retain its explicitly established target. A new request with a new explicit target changes that target. Preserve requested script, locale, terminology style and formality; do not infer these from nationality. Use a conventional form of the selected language when no variant is specified and no consequential ambiguity exists.

For mixed-language source files, detect passages rather than assigning the whole file to the first language found. Translate in-scope prose even if it differs from the main source language. Preserve already-target passages and the protected categories in SKILL.md. If the document is entirely in the selected target language, do not invent changes just to claim it was translated.

Record source languages and the target language/variant as human-readable names, with BCP 47 tags where confidently known. Unknown languages or unreliable OCR require verification; do not claim fluent translation of text that could not be read.

## Formats and real capabilities

Inspect the real content, not only the extension. Use a native parser/editor where available. Do not rename a PDF to DOCX or an image to PDF and call it conversion. If a format is not supported by the available tools, explain that specific limitation and use an available faithful output when appropriate. Password-protected content needs an accessible copy or an authorized password; do not guess or bypass protection.

| Type | Default translation handling | Additional checks |
| --- | --- | --- |
| PDF | Preserve PDF layout framework, native math and protected figures; reflow semantic paragraphs | All pages, geometry, formulas, table data/rules and fonts |
| Scanned PDF or document image | Script-appropriate OCR with image confirmation; create a readable text-based translation, PDF by default for document images | OCR confidence, reading order, numbers and missing regions; don't claim exact layout when unavailable |
| DOCX / ODT | Use a reliable format writer; keep styles, headings, tables, notes, fields and equation objects | Reopen and render; verify links, fields and semantic paragraphs |
| PPTX / presentation | Translate text boxes and in-scope speaker notes, preserving objects and slide structure | Every slide, overflow, reading order and existing emphasis |
| XLSX / CSV / TSV | Translate descriptive labels and prose; preserve data, formulas, sheet relations and file syntax | Formula/function integrity, cell references, data types, delimiters and quoted newlines |
| TXT / Markdown / HTML | Keep paragraph/heading/list structure; preserve code, URLs, markup attributes and identifiers unless explicitly in scope | Encoding, syntax, links and rendered/readable text |
| EPUB / other readable containers | Use a parser/writer if available; preserve navigation, order, metadata and assets | Reopen, chapters/TOC, resources and links |

Spreadsheets may use sheet names as formula references: translate a sheet name only with a writer that updates dependent references. Visible text in a formula result is different from its function name. For subtitle or other structured text, preserve identifiers/timestamps and use its format conventions. Executable code and arbitrary binary data are not ordinary document prose; translate comments/strings only when requested and preserve program semantics.

No fixed list of languages is required. Actual support depends on reading the source, translating it accurately and rendering its script. Say which part is unavailable if those conditions fail; do not advertise a skill file as a standalone translation engine.

## Fonts, shaping and direction

- Use locally available, embeddable or appropriately licensed fonts covering the target script. Do not package personal machine font paths, downloaded paper contents, credentials or unlicensed fonts with a shared skill.
- For Arabic, Hebrew and mixed RTL/LTR text, use a shaping/bidi-capable renderer. Inspect native letter joining, punctuation, numeral order, Latin model names, URLs and inline equations. Keep math order and reference identities unchanged. Do not reverse strings or use presentation-form substitutions as a generic fix.
- For Indic, Thai, Khmer and other complex scripts, verify combining marks, clusters, segmentation and permitted line breaks. Increased line height may be needed; splitting a cluster is not an acceptable fit strategy.
- For Chinese, Japanese and Korean, respect script-specific punctuation and line-breaking. Do not confuse Simplified/Traditional variants. For Latin/Cyrillic/Greek text, verify accents, ligatures and font variants.
- Choose a natural typographic equivalent for source emphasis. Preserve actual bold/italic semantics where the target script supports them; do not silently replace italic with another unrelated font. Explain a concrete renderer/font limitation if emphasis cannot be represented faithfully.

## Names and language labels

Preserve the title in its source language for both basenames. Translate the title inside the document with the rest of the prose. Examples of target labels include `中文版`, `繁體中文版`, `English version`, `日本語版`, `한국어판`, `version française`, `deutsche Fassung`, `نسخة عربية`. These are examples, not a language whitelist; use a natural label for another target and include a requested locale when needed.

An English-source title does not require English output. A Japanese-source title does not need to be converted into English for the filename. When several targets are requested, produce one complete file per target with distinct labels. This language choice does not rename or retranslate earlier unrelated deliveries.

The optional naming helper uses the title and version label that have already been established:

```text
python <skill>/scripts/document_names.py <source.pdf> --title "<verified original-language title>" --version-label "English version"
```

It reports proposed paths and collisions without changing files. Set `--output-extension .docx` only when that output format has actually been chosen. Its only language-specific input is the version label; it does not use a fixed language list or infer the target from a filename.
