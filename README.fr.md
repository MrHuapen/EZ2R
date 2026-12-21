[English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · **Français**

<h1 align="center">EZ2R · Easy to Read</h1>
<p align="center">Lisez articles, manuels et autres documents dans la langue qui vous est la plus familière.</p>
<p align="center">
  <a href="ez2r/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-103f39?style=flat-square"></a>
  <img alt="Multilingual" src="https://img.shields.io/badge/EZ2R-Multilingual-39735c?style=flat-square">
  <a href="LICENSE"><img alt="MITNC-1.0" src="https://img.shields.io/badge/License-MITNC--1.0-red?style=flat-square"></a>
</p>

## Essayez avec un article

Joignez l’article à une conversation Codex et indiquez la langue souhaitée.

```text
$ez2r Traduis cet article en français.
```

![Dans la même conversation, une personne joint un article et demande une version chinoise. L’assistant lui renvoie le PDF traduit.](assets/ez2r-chat.png)

## Installer dans Codex

Envoyez cette demande dans une conversation Codex :

```text
$skill-installer Installe la compétence ez2r depuis https://github.com/MrHuapen/EZ2R/tree/main/ez2r
```

## Un article, quatre langues

Voici les premières pages intégrales d’*Attention Is All You Need*, de Vaswani et ses collègues (NIPS 2017). En haut figurent l’original anglais et la traduction en chinois simplifié, en bas les traductions russe et française. Chaque version compte 11 pages. Cliquez sur l’image pour comparer les signatures, l’introduction et les notes de bas de page. [Article original](https://papers.nips.cc/paper/7181-attention-is-all-you-need)

[![Premières pages intégrales en anglais, chinois simplifié, russe et français](assets/ez2r-four-languages.png)](assets/ez2r-four-languages.png)

## Ce que vous retrouverez dans la traduction

EZ2R traduit les paragraphes, les légendes, les notes et les annexes. Les équations conservent leurs symboles et leur numérotation. Dans les tableaux, chaque valeur reste associée à son en-tête traduit. Les noms des auteurs et de leurs établissements gardent leur graphie d’origine. Par défaut, les inscriptions à l’intérieur des figures restent dans leur langue d’origine.

Pour les PDF, EZ2R vise à conserver les dimensions et le nombre de pages, puis vérifie la lisibilité de chaque page après la mise en forme. Pour les documents modifiables, le format d’origine est conservé lorsque les outils disponibles le permettent. Si vous omettez la langue cible, EZ2R adopte celle de votre demande.

[Instructions de la compétence](ez2r/SKILL.md) · [Guide des formats](ez2r/references/language-and-formats.md)

## Vérification des traductions

EZ2R compare le document enregistré avec l’original et le plan de traduction. Les contrôles portent sur les sigles, les omissions, les formules, la mise en page et certains objets Office. Le sens et le rendu visuel nécessitent une relecture. Voir le [protocole de vérification](ez2r/references/acceptance.md).

## Licence

La compétence EZ2R, ses scripts et sa documentation d’origine sont distribués sous la [licence MIT + NO CLAUDE (MITNC-1.0)](LICENSE). La section 2 exclut Anthropic et les autres parties qui y sont définies du bénéfice de la licence, y compris pour l’entraînement, l’évaluation et la distillation de modèles. Selon la section 2(c), les utilisateurs indépendants peuvent choisir leurs outils pour leurs propres besoins. L’article présenté en exemple et son contenu restent soumis à leurs propres conditions d’utilisation.
