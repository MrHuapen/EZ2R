# EZ2R

Translate a whole paper and keep it readable as a paper. EZ2R is a multilingual Codex skill for readers who need to follow a derivation, compare values in a table, or trace a citation in another language.

[Install in Codex](#install-in-codex) · [中文使用说明](#中文使用说明)

## One paper in four languages

Start with the title, then look at the footnotes. Across all four pages, the title and prose change language while the authors, affiliations, and email addresses stay recognizable. Each translation of this 11-page paper also runs to 11 pages.

[![Complete first pages of Attention Is All You Need. Top row: English original and Simplified Chinese. Bottom row: Russian and French.](assets/ez2r-four-languages.png)](assets/ez2r-four-languages.png)

*Click the image to inspect the complete pages at full resolution. Paper by Ashish Vaswani and coauthors, NIPS 2017. Translated editions prepared with EZ2R.* [Original paper](https://papers.nips.cc/paper/7181-attention-is-all-you-need)

## Install in Codex

Paste this request into Codex:

```text
$skill-installer Install the ez2r skill from https://github.com/MrHuapen/EZ2R/tree/main/ez2r
```

Then attach a paper or give Codex its local path and ask:

```text
$ez2r Translate the attached paper into French. Save the translated PDF beside the original.
```

Name your target language when it matters. If you leave it out, EZ2R uses the language of your request. You can specify a regional or script variant, such as Brazilian Portuguese or Traditional Chinese.

## What happens to the document?

| Part of the document | How EZ2R handles it |
| --- | --- |
| Body text and footnotes | Translates whole paragraphs, including notes, captions, and substantive appendices. Text reflows to suit the target language. |
| Equations and tables | Preserves mathematical notation, units, numbering, and numerical values. Translates table headings and prose cells. |
| Figures | Retains the artwork and its internal labels by default. Translates the caption and surrounding explanation. |
| Names and references | Keeps author and institution names in their original form, along with citation numbers and formal identifiers. |
| Page layout | Uses the original page size and count as the PDF target. Checks rendered pages for clipping, collisions, font coverage, and reading order. |

The conversation model translates the prose. The host supplies file access, fonts, and format-specific tools. EZ2R also includes Python helpers for inspecting PDF structure, rendering pages, comparing an output against its source, and planning filenames. [Skill instructions](ez2r/SKILL.md) · [PDF helpers](ez2r/scripts)

## 中文使用说明

在 Codex 中按上面的方式安装，附上论文后可以直接这样说：

```text
$ez2r 把这篇论文翻译成简体中文，保留作者姓名和机构原名，把译文 PDF 保存到原文件旁边。
```

也可以把目标语言换成俄语、法语或其他语言。上方四宫格取自四份 PDF 的完整首页，可以放大对照标题、摘要、引言和作者脚注。处理 Word、幻灯片等可编辑文件时，EZ2R 会根据当前环境可用的工具尽量保留原格式。[语言与文件格式说明](ez2r/references/language-and-formats.md)
