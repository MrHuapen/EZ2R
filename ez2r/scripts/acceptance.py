"""Recompute file diagnostics and validate the associated review record."""

from automatic import audit
import argparse
import hashlib
import json
from pathlib import Path
import sys

RULES = {
    "scope": "User instructions, source and target language/variant, format, approved exceptions, confidentiality and translation method.",
    "paths": "Verify title/subtitle, version label, paths, collisions, source integrity, managed attachments and revision backup.",
    "coverage": "Reconcile every source anchor including headings, notes, captions, appendices and references. Resolve omissions, duplicates, OCR errors and untranslated prose.",
    "meaning": "Compare paragraphs for claims, qualifiers, negation, relationships, cross-page order, numbers, signs, units and identifiers.",
    "terms": "Check glossary consistency, verified acronym expansions at first use, proper names, models and code.",
    "attribution": "Compare verbatim names, grades, affiliations, affiliation markers, links and biographies.",
    "type": "Check actual fonts and emphasis, shaping, direction, punctuation, missing glyphs and substitution.",
    "inline": "Reconcile ALL inline math occurrences against source, including single letters, definitions, tables and captions. Record counts, locations and glyph/style comparison.",
    "display": "Reconcile ALL display equations, symbols, indices, alignment, numbering, references and surrounding text. Record counts and locations.",
    "math_consistency": "Compare repeated symbols across inline, display and nomenclature against original distinctions. Check operators, roman/italic/bold, Greek, primes, accents and nested scripts.",
    "figures": "Check protected figure interiors, labels, translated captions, positions and cross-references.",
    "tables": "Check headings, cells, units, data, order, boundaries, rules and merged cells.",
    "navigation": "Verify citation identities, references, links, destinations and clickable areas.",
    "layout": "Check page geometry, columns, reading order, actual size/leading, larger-font trial where appropriate, blanks, collisions and clipping.",
    "native": "Exercise applicable fields, document styles, equations, slide notes, spreadsheet formulas and cell references, markup and code.",
    "specific": "List and verify additional user, format, revision and reference-file requirements individually in evidence or a linked work record.",
    "checks": "Review all diagnostics, warnings, repairs, neighboring content and regression results on this exact candidate.",
}


def fingerprint(path):
    return [str(path.resolve()), hashlib.sha256(path.read_bytes()).hexdigest()]


def template(src, out, plan=None):
    if src.samefile(out) or not out.stat().st_size:
        raise ValueError("Require separate source and nonempty candidate")
    checks = RULES.copy()
    files = fingerprint(src), fingerprint(out)
    result = json.loads(json.dumps(audit(src, out, plan)))
    if files != (fingerprint(src), fingerprint(out)):
        raise ValueError("Files changed during audit")
    for n in range(1, len(result["target"]) + 1):
        checks[f"page_{n}"] = (
            "Inspect rendered page against source. Record locations and findings."
        )
    for code in sorted(result["review"]):
        checks["review_" + code] = (
            "Investigate automatic.review." + code + " and document the resolution."
        )
    if not result["target"]:
        checks["sections"] = (
            "Record all rendered pages or sections inspected and findings per section."
        )
    return dict(
        source=files[0],
        candidate=files[1],
        automatic=result,
        checks={
            k: dict(requirement=v, status="pending", evidence="")
            for k, v in checks.items()
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "check"))
    for name in ("source", "candidate", "record"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--plan", type=Path, help="JSON of ordered anchors, terms and protected content"
    )
    parser.add_argument(
        "--published",
        type=Path,
        help="Verify the delivered copy against the reviewed candidate",
    )
    a = parser.parse_args()
    if a.published and a.action != "check":
        parser.error("--published is only for check")
    plan = json.loads(a.plan.read_text(encoding="utf-8-sig")) if a.plan else {}
    if not isinstance(plan, dict):
        parser.error("Expected a JSON object")

    expected = template(a.source, a.candidate, plan)
    if a.action == "init":
        with a.record.open("x", encoding="utf-8") as f:
            json.dump(expected, f, ensure_ascii=False, indent=2)
        print("Pending review:", len(expected["checks"]))
        blocks = expected["automatic"]["blocking"]
        if blocks:
            print("BLOCKED:", ", ".join(blocks))
            return 1
        return 0
    data = json.loads(a.record.read_text(encoding="utf-8-sig"))
    issues = [
        key
        for key in ("source", "candidate", "automatic")
        if data.get(key) != expected[key]
    ]
    issues.extend(expected["automatic"]["blocking"])
    if set(data.get("checks", {})) != set(expected["checks"]):
        issues.append("check inventory")
    if not plan or not {"anchors", "terms"} <= plan.keys():
        issues.append("final acceptance requires --plan with anchors and terms")
    if a.published:
        if (
            not a.published.is_file()
            or a.published.samefile(a.source)
            or a.published.name != a.candidate.name
            or fingerprint(a.published)[1] != expected["candidate"][1]
        ):
            issues.append("published copy differs")
    seen = set()
    for key, spec in expected["checks"].items():
        row = data.get("checks", {}).get(key, {})
        allowed = (
            ("pass",)
            if key.startswith(("page_", "review_"))
            or key
            in (
                "scope",
                "paths",
                "coverage",
                "meaning",
                "specific",
                "checks",
                "sections",
            )
            else ("pass", "na")
        )

        if not isinstance(row, dict):
            issues.append(key)
            continue
        evidence = row.get("evidence")
        if isinstance(evidence, str):
            normalized = " ".join(evidence.lower().split())
            if normalized in seen or len(normalized) < 6:
                issues.append(key)
            seen.add(normalized)
        if (
            row.get("requirement") != spec["requirement"]
            or row.get("status") not in allowed
            or not isinstance(evidence, str)
            or evidence.strip().lower()
            in (
                "",
                "pass",
                "ok",
                "na",
                "n/a",
                "pending",
                "done",
                "通过",
                "无",
                "已检查",
                "不适用",
            )
        ):
            issues.append(key)
    if issues:
        print(
            "BLOCKED: stale, missing or unresolved:", ", ".join(dict.fromkeys(issues))
        )
        return 1
    print(
        "Automated checks and review coverage complete. Meaning and visual quality require human judgment."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
