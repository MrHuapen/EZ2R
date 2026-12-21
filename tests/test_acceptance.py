"""Synthetic, offline regression fixtures. No papers or user data required."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pymupdf as fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ez2r" / "scripts"))
import acceptance
from automatic import audit, definitions


def pdf(path, lines, width=350):
    with fitz.open() as doc:
        page = doc.new_page(width=width, height=400)
        for y, t, font in lines:
            page.insert_text((24, y), t, fontname=font, fontsize=10)
        doc.save(path)
    return path


class Review(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source.txt"
        self.out = self.root / "copy.txt"
        self.src.write_text(
            "The transportation network (TN) connects 21 nodes.", encoding="utf8"
        )
        self.out.write_text(
            "交通网（transportation network，TN）连接21个节点。", encoding="utf8"
        )
        self.plan = {
            "terms": {"TN": {"full": "transportation network", "target": "交通网"}}
        }
        self.plan["anchors"] = [
            dict(
                id="paragraph",
                source=self.src.read_text(encoding="utf8"),
                target=self.out.read_text(encoding="utf8"),
            )
        ]
        self.planfile = self.root / "plan.json"
        self.planfile.write_text(json.dumps(self.plan))
        self.record = self.root / "review.json"

    def run_cli(self, action, *extra):
        with patch.object(
            sys,
            "argv",
            [
                "acceptance",
                action,
                str(self.src),
                str(self.out),
                str(self.record),
                "--plan",
                str(self.planfile),
                *extra,
            ],
        ):
            return acceptance.main()

    def test_abstract(self):
        self.assertEqual(
            definitions(self.src.read_text(encoding="utf8"))["TN"],
            "transportation network",
        )
        self.assertEqual(audit(self.src, self.out, self.plan)["blocking"], {})
        self.out.write_text(
            "交通网（TN）。后文才有交通网（transportation network，TN）。",
            encoding="utf8",
        )
        self.assertIn("term_TN", audit(self.src, self.out, self.plan)["blocking"])

    def test_wrong_term_or_expansion(self):
        for t in (
            "交通网（transit network，TN）",
            "物理网（transportation network，TN）",
            "无该定义",
        ):
            self.out.write_text(t, encoding="utf8")
            self.assertIn("term_TN", audit(self.src, self.out, self.plan)["blocking"])

    def test_different_column_order(self):
        p = pdf(
            self.root / "p.pdf",
            [(220, "TN", "helv"), (40, "transportation network (TN)", "helv")],
        )
        self.assertEqual(audit(self.src, p)["terms"]["TN"][0], "defined")

    def test_placeholder(self):
        self.out.write_text("{{MATH_001}}", encoding="utf8")
        self.assertEqual(self.run_cli("init"), 1)

    def test_anchors(self):
        anchor = dict(
            id="A", source=self.src.read_text(encoding="utf8"), target="不存在的段落"
        )
        r = audit(self.src, self.out, {"anchors": [anchor]})
        self.assertIn("anchor_target_A", r["blocking"])
        with self.assertRaises(ValueError):
            audit(self.src, self.out, {"anchors": [anchor, anchor]})

    def test_extra_and_untranslated(self):
        line = "This is a very long untranslated English sentence."
        self.src.write_text(
            line + "\nMissing second source paragraph.", encoding="utf8"
        )
        self.out.write_text(line + "\n" + line, encoding="utf8")
        r = audit(
            self.src, self.out, {"anchors": [dict(id="A", source=line, target=line)]}
        )["review"]
        for k in ("unmapped_source_1", "p1_duplicates", "p1_unchanged", "unchanged_A"):
            self.assertIn(k, r)

    def test_metadata_and_tokens(self):
        self.out.write_text("20 kg [1] + (2) “", encoding="utf8")
        r = audit(
            self.src,
            self.out,
            {
                "title": "标题",
                "filename": "a.txt",
                "target_script": "Han",
                "protected": ["12345"],
            },
        )
        self.assertEqual(len(r["blocking"]), 4)
        for key in ("numbers", "pairs", "citations", "equations", "units"):
            self.assertIn("p1_" + key, r["review"])

    def test_layout_and_math(self):
        a = pdf(
            self.root / "formula.pdf",
            [(30, "x", "tiit"), (70, "Test paragraph here", "hebo")],
        )
        b = pdf(
            self.root / "broken.pdf",
            [
                (30, "x", "tiro"),
                (70, "Test paragraph here", "helv"),
                (71, "Overprinted paragraph", "helv"),
                (5, "Title", "helv"),
            ],
            330,
        )
        box = dict(
            source_page=1,
            target_page=1,
            source_rect=[20, 10, 50, 40],
            target_rect=[20, 10, 50, 40],
        )
        r = audit(a, b, {"regions": [box], "math": [box], "layout": {"min_size": 12}})
        for key in (
            "p1_geometry",
            "p1_overlap",
            "p1_overflow",
            "p1_math_runs",
            "p1_lost_bold",
            "p1_min_size",
            "math_0",
        ):
            self.assertIn(key, r["review"])
        self.assertIn("region_0", r["blocking"])

    def test_unchanged_math(self):
        lines = [(30, "k", "tiit")]
        a = pdf(self.root / "a.pdf", lines)
        b = pdf(self.root / "b.pdf", lines)
        box = dict(
            source_page=1,
            target_page=1,
            source_rect=[20, 10, 50, 40],
            target_rect=[20, 10, 50, 40],
        )
        r = audit(a, b, {"regions": [box], "math": [box]})
        self.assertFalse(r["blocking"])
        self.assertNotIn("math_0", r["review"])

    def test_native(self):
        for ext, node in [
            ("xlsx", '<c r="A1"><f>SUM(A2:A3)</f></c>'),
            ("docx", "<oMath>x</oMath>"),
            ("pptx", "<sp/>"),
        ]:
            a, b = [self.root / (name + "." + ext) for name in ("a", "b")]
            for file, obj in [(a, node), (b, "")]:
                with ZipFile(file, "w") as z:
                    z.writestr("part.xml", f"<root><p><t>Text</t></p>{obj}</root>")
            self.assertIn("native_changes", audit(a, b)["review"])

    def test_record(self):
        self.assertEqual(self.run_cli("init"), 0)
        self.assertEqual(self.run_cli("check"), 1)
        data = json.loads(self.record.read_text(encoding="utf8"))
        for key, row in data["checks"].items():
            row.update(status="pass", evidence="Synthetic evidence for " + key)

        def save():
            self.record.write_text(json.dumps(data), encoding="utf8")

        save()
        self.assertEqual(self.run_cli("check"), 0)
        copy = self.root / "delivery" / self.out.name
        copy.parent.mkdir()
        copy.write_bytes(self.out.read_bytes())
        self.assertEqual(self.run_cli("check", "--published", str(copy)), 0)
        copy.write_bytes(b"wrong")
        self.assertEqual(self.run_cli("check", "--published", str(copy)), 1)
        data["automatic"]["anchors"] = 100
        save()
        self.assertEqual(self.run_cli("check"), 1)
        data["automatic"]["anchors"] = 1
        data["checks"]["inline"]["evidence"] = data["checks"]["display"]["evidence"]
        save()
        self.assertEqual(self.run_cli("check"), 1)
        data["checks"]["inline"]["evidence"] = "Reviewed inline expressions"
        save()
        self.out.write_text("revised", encoding="utf8")
        self.assertEqual(self.run_cli("check"), 1)

    def test_plan_contract(self):
        self.assertIn(
            "empty_map", audit(self.src, self.out, {"anchors": []})["blocking"]
        )
        self.plan["anchors"][0]["protected"] = True
        self.assertIn(
            "changed_protected_paragraph",
            audit(self.src, self.out, self.plan)["blocking"],
        )
        with self.assertRaises(ValueError):
            audit(self.src, self.out, {"terms": {"TN": {"ful": "transit"}}})

    def test_markup(self):
        a = self.root / "a.md"
        b = self.root / "b.md"
        a.write_text("[A](https://example.org) and `v`")
        b.write_text("changed")
        result = audit(a, b)["review"]
        self.assertIn("markup_code", result)
        self.assertIn("markup_urls", result)

    def test_pdf_replay_and_link_change(self):
        a = pdf(self.root / "reference.pdf", [(30, "Title", "helv"), (55, "x", "tiit")])
        b = self.root / "revision.pdf"
        with fitz.open(a) as doc:
            doc[0].insert_link(
                dict(
                    kind=fitz.LINK_URI,
                    uri="https://example.org",
                    **{"from": fitz.Rect(20, 12, 80, 35)},
                )
            )
            doc.save(b)
        rec = acceptance.template(a, b)
        self.assertIn("p1_links", rec["automatic"]["review"])
        self.assertEqual(json.loads(json.dumps(rec)), acceptance.template(a, b))

    def test_full_expansion_in_target_language(self):
        self.out.write_text("transportation network (TN)", encoding="utf8")
        spec = {
            "terms": {
                "TN": {
                    "target": "transportation network",
                    "full": "transportation network",
                }
            }
        }
        self.assertNotIn("term_TN", audit(self.src, self.out, spec)["blocking"])

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            acceptance.template(self.src, self.src)
        with self.assertRaises(ValueError):
            audit(self.src, self.out, {"ancors": []})
        self.out.write_bytes(b"")
        with self.assertRaises(ValueError):
            acceptance.template(self.src, self.out)


if __name__ == "__main__":
    unittest.main()
