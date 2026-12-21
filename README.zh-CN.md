[English](README.md) · **简体中文** · [Русский](README.ru.md) · [Français](README.fr.md)

<h1 align="center">EZ2R · Easy to Read</h1>
<p align="center">让你用自己最熟悉的语言，轻松阅读论文、手册和其他外文资料。</p>
<p align="center">
  <a href="ez2r/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-103f39?style=flat-square"></a>
  <img alt="Multilingual" src="https://img.shields.io/badge/EZ2R-Multilingual-39735c?style=flat-square">
  <a href="LICENSE"><img alt="MITNC-1.0" src="https://img.shields.io/badge/License-MITNC--1.0-red?style=flat-square"></a>
</p>

## 拿一篇论文试试

在 Codex 对话里附上论文，告诉它你想读哪种语言。

```text
$ez2r 把这篇论文翻译为中文版
```

![同一聊天窗口中，用户附上论文并输入「$ez2r 把这篇论文翻译为中文版」，助手回复可下载的中文版 PDF。](assets/ez2r-chat.png)

## 在 Codex 中安装

将下面这句话发给 Codex：

```text
$skill-installer 请从以下地址安装 ez2r 技能 https://github.com/MrHuapen/EZ2R/tree/main/ez2r
```

## 同一篇论文，四种语言

下图是 Vaswani 等人发表于 NIPS 2017 的《Attention Is All You Need》。上排是英文原版与简体中文版，下排是俄语版与法语版，四份均为 11 页。点击放大，可以从作者署名一直对照到引言和页底脚注。 [论文原文](https://papers.nips.cc/paper/7181-attention-is-all-you-need)

[![英文、简体中文、俄语和法语四个版本的完整首页](assets/ez2r-four-languages.png)](assets/ez2r-four-languages.png)

## 译文里保留了什么

EZ2R 翻译正文、图表标题、脚注和附录。对照推导时，可以沿用原文的数学符号和公式编号；查表时，表头已经译好，数值仍在对应位置。作者姓名、机构名称保留原文，图内标注默认沿用原图。

对于 PDF，EZ2R 以保留原页幅和页数为目标，并逐页检查排版。对于可编辑文档，会根据可用工具尽量保留原格式。如果没有指定目标语言，就按你发出请求时所用的语言翻译。

[技能说明](ez2r/SKILL.md) · [文件格式指南](ez2r/references/language-and-formats.md)

## 翻译验收

EZ2R 会把实际输出文件与原文、按阅读顺序编排的翻译计划逐项比对，检查缩写首次定义、段落遗漏、公式字体、受保护区域、版面和部分 Office 对象。交付前重新运行检测，翻译语义与视觉效果仍需逐页复核。命令与适用范围见[验收说明](ez2r/references/acceptance.md)。

## 许可证

EZ2R 原创技能、脚本及配套文档采用 [MIT + NO CLAUDE 许可证（MITNC-1.0）](LICENSE)。第 2 条将 Anthropic 及其他被列明的主体排除在授权范围之外，涉及模型训练、评测、蒸馏等用途。根据第 2(c) 条，独立用户仍可为自身目的选择使用的工具。示例论文及其内容适用各自的授权条款。
