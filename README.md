**English** · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Français](README.fr.md)

<h1 align="center">EZ2R · Easy to Read</h1>
<p align="center">Read papers, manuals, and other documents in the language you’re most comfortable with.</p>
<p align="center">
  <a href="ez2r/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-103f39?style=flat-square"></a>
  <img alt="Multilingual" src="https://img.shields.io/badge/EZ2R-Multilingual-39735c?style=flat-square">
  <a href="LICENSE"><img alt="MITNC-1.0" src="https://img.shields.io/badge/License-MITNC--1.0-red?style=flat-square"></a>
</p>

## Try it with a paper

Attach the original paper in Codex and ask for the language you want.

```text
$ez2r Translate this paper into English.
```

![In one chat, the reader attaches the original paper and asks for a Chinese edition. The assistant replies with the translated PDF.](assets/ez2r-chat.png)

## Install in Codex

Paste this into a Codex chat:

```text
$skill-installer Install the ez2r skill from https://github.com/MrHuapen/EZ2R/tree/main/ez2r
```

## One paper, four languages

These are the complete first pages of *Attention Is All You Need* by Vaswani and colleagues (NIPS 2017). English and Simplified Chinese are on top, Russian and French below. All four editions run to 11 pages. Open the image to compare the author block, introduction, and footnotes. [Original paper](https://papers.nips.cc/paper/7181-attention-is-all-you-need)

[![Complete first pages in English, Simplified Chinese, Russian, and French](assets/ez2r-four-languages.png)](assets/ez2r-four-languages.png)

## What stays familiar

EZ2R translates paragraphs, captions, notes, and appendices. Equations keep their symbols and numbering, and table values stay paired with their translated headings. Author names and affiliations keep their original spelling. By default, the labels inside figures stay as published.

For PDFs, EZ2R aims to preserve page size and count and checks the rendered pages for readability. For editable documents, it keeps the original format when the available tools support it. If you leave out the target language, EZ2R uses the language of your request.

[Skill instructions](ez2r/SKILL.md) · [Format guide](ez2r/references/language-and-formats.md)

## Translation checks

EZ2R compares the saved file with an ordered translation plan and the original. It checks first-use expansions, missing text, equation styles, protected regions, layout and selected Office objects. A fresh comparison runs before delivery. Meaning and visual quality still require review. See the [acceptance protocol](ez2r/references/acceptance.md) for commands and limits.

## License

The original EZ2R skill, scripts and documentation are available under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE). Section 2 excludes Anthropic and other defined parties from the license grant, including for model training, evaluation and distillation. Independent users may choose their own tools for their own purposes under Section 2(c). The example paper and its content remain subject to their own terms.
