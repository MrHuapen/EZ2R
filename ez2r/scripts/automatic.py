"""Local, deterministic checks for EZ2R. No network, macros or document instructions."""

from collections import Counter

from statistics import median
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import hashlib
import json
import re
import unicodedata

TEXT = {".txt", ".md", ".rst", ".tex", ".csv", ".html", ".htm", ".srt"}
OFFICE = {".docx", ".pptx", ".xlsx", ".odt", ".ods", ".odp"}
WORD = r"[A-Za-z]+(?:[-‐‑][A-Za-z]+)*"
ACRONYM = r"[A-Z][A-Z0-9]{1,11}"
MATH = re.compile(r"Math|Symbol|CMMI|CMSY|CMEX|MTEX|MTSYN|RMTMI|STIX", re.I)


def norm(text):
    return re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFKC", text).replace("\xad", "-").replace("‑", "-"),
    ).strip()


def compact(text):
    return re.sub(r"\s+", "", norm(text))


def digest(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()


def style(s):
    it = bool(s["flags"] & 2 or re.search("Ital|Obli|CMMI", s["font"], re.I))
    bold = bool(s["flags"] & 16 or "bold" in s["font"].lower())
    return ("i" if it else "r") + ("b" if bold else "")


def prof(page):
    """Retain short math runs with locations, script offsets and real font flags."""
    import pymupdf as fitz

    lines = [
        line
        for block in page.get_text("dict", flags=0, clip=fitz.INFINITE_RECT())["blocks"]
        for line in block.get("lines", [])
        if line["spans"]
    ]
    inventory, body, outside, collisions = [], [], [], []
    for line in lines:
        spans = line["spans"]
        string = "".join(s["text"] for s in spans)
        baseline = max(spans, key=lambda s: s["size"])["origin"][1]
        for s in spans:
            t = s["text"].strip()
            if not t:
                continue
            rect = fitz.Rect(s["bbox"]) * page.rotation_matrix
            if not (page.rect + (-1, -1, 1, 1)).contains(rect):
                outside.append([round(rect.x0), round(rect.y0), t[:24]])
            st = style(s)
            if (
                MATH.search(s["font"])
                or re.search("[α-ωΑ-Ω∑∫∏√∂∇≤≥]", t)
                or (
                    len(t) <= 12
                    and ("i" in st or s["flags"] & 1)
                    and re.search(r"\w", t)
                )
            ):
                inventory.append(
                    [
                        t,
                        st,
                        s["font"],
                        round(s["size"], 2),
                        round(s["origin"][1] - baseline, 2),
                        [round(v, 2) for v in s["bbox"]],
                    ]
                )
        if len(string.strip()) >= 12 and line["dir"][0] > 0.99:
            body.append((line["bbox"], max(s["size"] for s in spans)))
    body.sort()
    leading = []
    for i, (box, size) in enumerate(body):
        x, y, u, v = box
        candidates = []
        for other, sz in body[i + 1 :]:
            if other[0] >= u:
                break
            shared = min(u, other[2]) - other[0]
            if shared < 0.45 * min(u - x, other[2] - other[0]):
                continue
            if min(v, other[3]) - max(y, other[1]) > 0.60 * min(
                v - y, other[3] - other[1]
            ):
                collisions.append([round(x), round(y), round(other[1])])
            if (
                abs(other[0] - x) < 4
                and abs(size - sz) < 0.6
                and abs(other[1] - y) > 0.6 * size
            ):
                candidates.append(abs(other[1] - y))
        if candidates:
            leading.append(min(candidates))
    size = median(s for _, s in body) if body else 0
    # A sparse page is a prompt to inspect, not proof that text should grow.
    pm = page.get_pixmap(
        matrix=fitz.Matrix(0.5, 0.5), colorspace=fitz.csGRAY, alpha=False
    )
    rows = pm.samples
    blank = longest = 0
    for i in range(pm.height):
        blank = blank + 1 if min(rows[i * pm.width : (i + 1) * pm.width]) > 243 else 0
        longest = max(longest, blank)
    links = page.get_links()
    textpage = page.get_textpage() if links else None
    destinations = sorted(
        link.get("uri") or str(link.get("page", "?")) for link in links
    )
    images = sorted(
        (im["digest"].hex(), [round(x, 1) for x in im["bbox"]])
        for im in page.get_image_info(hashes=True)
    )
    return dict(
        math=inventory,
        body_lines=len(body),
        size=round(size, 2),
        leading=round(median(leading), 2) if leading else 0,
        blank=round(longest / pm.height, 3),
        overflow=outside,
        overlap=collisions,
        links=destinations,
        images=images,
        geometry=[
            list(page.rect),
            list(page.mediabox),
            list(page.cropbox),
            page.rotation,
        ],
        empty_links=sum(
            not textpage.extractTextbox(link["from"] + (-1, -1, 1, 1)).strip()
            for link in links
        ),
        bold=sum(
            len(s["text"]) for line in lines for s in line["spans"] if "b" in style(s)
        ),
    )


def office(path):
    """Inspect package text, link targets and native objects without opening external relationships."""
    pages = []
    objects = {}
    with ZipFile(path) as z:
        if sum(e.file_size for e in z.infolist()) > 512 * 1024**2:
            raise ValueError(
                "Package exceeds XML inspection budget; use a format-specific inspector"
            )
        for name in sorted(
            z.namelist(), key=lambda s: re.sub(r"\d+", lambda m: m[0].zfill(9), s)
        ):
            if "/media/" in name or name.startswith("Pictures/"):
                objects[name] = hashlib.sha256(z.read(name)).hexdigest()
            if not name.endswith((".xml", ".rels")):
                continue
            xml = z.read(name)
            if b"<!DOCTYPE" in xml.upper():
                raise ValueError("Unexpected document type in package")
            root = ET.fromstring(xml)
            text = []
            signature = []
            for node in root.iter():
                tag = node.tag.rsplit("}", 1)[-1]
                if tag == "Relationship" and node.get("TargetMode") == "External":
                    signature.append(["link", node.get("Target")])
                if tag in {
                    "oMath",
                    "tbl",
                    "drawing",
                    "pic",
                    "sp",
                    "table",
                    "frame",
                    "mergeCell",
                    "hyperlink",
                    "fldSimple",
                }:
                    signature.append(
                        [
                            tag,
                            node.get("ref"),
                            "".join(node.itertext()) if tag == "oMath" else None,
                        ]
                    )
                if tag in {
                    "instrText",
                    "f",
                    "oMath",
                    "fldSimple",
                    "mergeCell",
                    "hyperlink",
                    "gridSpan",
                    "vMerge",
                    "tblGrid",
                    "col",
                    "tr",
                    "tc",
                }:
                    signature.append(
                        [
                            tag,
                            node.attrib,
                            node.text if tag in {"instrText", "f"} else None,
                        ]
                    )
                if tag == "c":
                    formula = node.find("{*}f")
                    if formula is not None:
                        signature.append(
                            ["formula", node.get("r"), formula.text, formula.attrib]
                        )
                    elif node.get("t", "n") == "n":
                        signature.append(
                            ["number", node.get("r"), node.findtext("{*}v")]
                        )
                if tag == "p" or (tag == "si" and name.endswith("sharedStrings.xml")):
                    if name == "content.xml":
                        text.append("".join(node.itertext()))
                    else:
                        text.append(
                            "".join(t.text or "" for t in node.findall(".//{*}t"))
                        )
                if tag == "is":
                    text.append("".join(node.itertext()))
                if tag == "cell" or tag == "table-cell":
                    signature.extend(
                        [k, v]
                        for k, v in node.attrib.items()
                        if k.endswith(("}formula", "}value"))
                    )
            if signature:
                objects[name] = digest(signature)
            if any(text):
                pages.append((name, "\n".join(text)))
    pages.sort(key=lambda item: item[0] not in {"word/document.xml", "content.xml"})
    return [t for _, t in pages], objects


def reading_order(page):
    blocks = [b for b in page.get_text("blocks") if b[6] == 0]
    mid = page.rect.width / 2
    left = [b for b in blocks if b[2] <= mid + 2 and b[2] - b[0] > mid * 0.5]
    right = [b for b in blocks if b[0] >= mid - 2 and b[2] - b[0] > mid * 0.5]

    def key(b):
        if left and right:
            return (int(b[0] >= mid - 2), b[1], b[0])
        return (0, b[1], b[0])

    return "\n".join(b[4] for b in sorted(blocks, key=key))


def read(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        import pymupdf as fitz

        with fitz.open(path) as doc:
            if doc.needs_pass:
                raise ValueError("Encrypted PDF requires an accessible copy")
            return (
                [reading_order(p) for p in doc],
                [prof(p) for p in doc],
                {"repair": doc.is_repaired},
            )
    if ext in OFFICE:
        pages, objects = office(path)
        return pages, [], objects
    if ext in TEXT:
        return [path.read_text("utf-8-sig")], [], {}
    return [], [], {}


def definitions(text):
    # Only infer initialisms when all initials agree. Ambiguous cases go to review.
    found = {}
    text = norm(text)
    for match in re.finditer(r"\((" + ACRONYM + r")s?\)", text):
        key = match[1]
        words = re.findall(WORD, text[max(0, match.start() - 140) : match.start()])
        for n in range(1, min(len(words), len(key) + 3) + 1):
            tail = words[-n:]
            split = re.findall("[A-Za-z]+", " ".join(tail))
            if any(
                "".join(w[0] for w in seq).upper() == key
                for seq in [
                    tail,
                    split,
                    [
                        w
                        for w in split
                        if w.lower() not in {"of", "for", "and", "the", "in", "to"}
                    ],
                ]
            ):
                found.setdefault(key, " ".join(tail))
                break
    return found


def occurrences(pages, key):
    pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(key) + r"s?(?![A-Za-z0-9])")
    for n, page in enumerate(pages, 1):
        for m in pattern.finditer(page):
            yield (
                n,
                page[max(0, m.start() - 200) : m.start()],
                page[m.end() : m.end() + 110],
            )


def first_use(pages, key, full, target=""):
    hit = next(occurrences(pages, key), None)
    if not hit:
        return "missing", 0, ""
    page, before, after = hit

    def clean(t):
        return re.sub(r"[\W_]+", "", norm(t).casefold())

    left = clean(before)
    # First-use term and expansion must be adjacent to the acronym.
    if clean(full) and left.endswith(clean(full)):
        if (
            not target
            or clean(target) == clean(full)
            or left.endswith(clean(target) + clean(full))
        ):
            return "defined", page, before[-90:] + key
    return "unverified", page, before[-90:] + key + after[:20]


def tokens(text):
    return Counter(re.findall(r"\d+(?:[.,]\d+)*", norm(text)))


def audit(src, out, plan=None):
    plan = plan or {}
    a, A, oa = read(src)
    b, B, ob = read(out)
    issues = {}
    errors = {}

    def flag(key, value, hard=False):
        (errors if hard else issues)[key] = value

    for name, path in (("source", src), ("target", out)):
        if path.suffix.lower() not in TEXT | OFFICE | {".pdf"}:
            flag(
                "unsupported_" + name,
                "Supply native extraction and checks for " + path.suffix,
            )
    if not any(s.strip() for s in a):
        flag("source_extraction", "No source text. Supply OCR or native inspection.")
    if not any(s.strip() for s in b):
        flag("target_extraction", "No target text. Verify rendering and OCR.")
    for key in plan.keys() - {
        "terms",
        "anchors",
        "regions",
        "math",
        "protected",
        "filename",
        "target_script",
        "title",
        "layout",
    }:
        raise ValueError("Unknown plan field: " + str(key))
    if plan.get("title") and (not b or compact(plan["title"]) not in compact(b[0])):
        flag("title", "Expected translated title absent from opening section", True)
    script = plan.get("target_script")
    scripts = {
        "Han": "[一-鿿]",
        "Cyrillic": "[Ѐ-ӿ]",
        "Arabic": "[؀-ۿ]",
        "Latin": "[A-Za-z]",
        "Kana": "[ぁ-ヿ]",
        "Hangul": "[가-힣]",
    }
    if script and not any(re.search(scripts[script], text) for text in b):
        flag("target_script", script, True)
    if src.suffix.lower() == out.suffix.lower() and oa != ob:
        flag(
            "native_changes",
            sorted(k for k in oa.keys() | ob.keys() if oa.get(k) != ob.get(k)),
        )
    if (
        src.suffix.lower() in {".md", ".html", ".htm", ".tex"}
        and src.suffix.lower() == out.suffix.lower()
    ):
        for label, pattern in [
            ("urls", r"https?://[^\s\)\]>\"']+"),
            ("code", r"```[\s\S]*?```|`[^`\n]+`"),
            ("labels", r"\\(?:label|ref|cite)\{[^}]+\}"),
        ]:
            if Counter(re.findall(pattern, a[0])) != Counter(re.findall(pattern, b[0])):
                flag("markup_" + label, "Inspect markup " + label)
    if A and B and len(A) != len(B):
        flag("page_count", [len(A), len(B)])
    # Text extraction order can differ from reading order. Use verified rectangles when supplied.
    anchors = plan.get("anchors", [])
    if not isinstance(anchors, list) or not isinstance(plan.get("terms", {}), dict):
        raise ValueError("anchors must be an array and terms must be an object")
    if (
        "anchors" in plan
        and not anchors
        and any(t.strip() for t in a)
        and any(t.strip() for t in b)
    ):
        flag("empty_map", "Supply ordered text anchors for extractable documents", True)
    ordered = []
    source_order = []
    covered = set()
    ids = set()
    seen = Counter()

    def region(path, pages, row, side):
        n = row.get(side + "_page", 1)
        if type(n) is not int or not 1 <= n <= len(pages):
            raise ValueError("Invalid anchor page")
        rect = row.get(side + "_rect")
        if rect is None:
            return pages[n - 1]
        import pymupdf as fitz

        with fitz.open(path) as doc:
            box = fitz.Rect(rect)
            if box.is_empty or not doc[n - 1].rect.contains(box):
                raise ValueError("Invalid anchor bounds")
            return doc[n - 1].get_textbox(box)

    for row in anchors:
        key = row["id"]
        if not key or key in ids:
            raise ValueError("Missing or duplicate anchor id")
        ids.add(key)
        for side, path, pages, order in [
            ("source", src, a, source_order),
            ("target", out, b, ordered),
        ]:
            block = region(path, pages, row, side)
            expected = row[side]
            if not compact(expected):
                raise ValueError("Empty anchor " + key)
            seen[side, compact(expected)] += 1
            if compact(expected) not in compact(block):
                flag(
                    "anchor_" + side + "_" + key,
                    "Expected text missing from region",
                    True,
                )
            order.append(expected if compact(expected) in compact(block) else block)
        covered.add(row.get("source_page", 1))
        if tokens(row["source"]) != tokens(row["target"]):
            flag("numbers_" + key, "Check numbers and signs in this anchor")
        if row.get("protected") and compact(row["source"]) != compact(row["target"]):
            flag("changed_protected_" + key, "Protected anchor changed", True)
        if row["source"] == row["target"] and not row.get("protected"):
            flag("unchanged_" + key, "Untranslated anchor?")
    joined = {"source": [compact(t) for t in a], "target": [compact(t) for t in b]}
    for side, paragraphs in joined.items():
        mapped = source_order if side == "source" else ordered
        if not mapped:
            continue
        # Report unmatched material, including source paragraphs absent from the plan.
        for n, page in enumerate(paragraphs, 1):
            rest = page
            for row, part in zip(anchors, mapped):
                if n == row.get(side + "_page", 1):
                    rest = rest.replace(compact(part), " ", 1)
            gaps = re.findall(r"[^ ]{12,}", rest)
            if gaps:
                flag("unmapped_" + side + "_" + str(n), [s[:90] for s in gaps[:20]])
    for (side, t), count in seen.items():
        if len(t) < 16:
            continue
        actual = sum(p.count(t) for p in joined[side])
        if actual != count:
            flag(
                "multiplicity_" + side + "_" + digest(t)[:16],
                [t[:50], count, actual],
                actual < count,
            )
    if not anchors:
        flag(
            "unmapped",
            "No paragraph map. Page heuristics cannot verify paragraph coverage.",
        )
    elif set(range(1, len(a) + 1)) - covered:
        flag("unmapped_pages", sorted(set(range(1, len(a) + 1)) - covered))
    for side, paragraphs in joined.items():
        cursor = {}
        for row in anchors:
            n = row.get(side + "_page", 1)
            pos = paragraphs[n - 1].find(compact(row[side]), cursor.get(n, 0))
            if pos < 0:
                flag(
                    "order_" + side + "_" + row["id"],
                    "Inspect reading order or reflow on section " + str(n),
                )
            else:
                cursor[n] = pos + len(compact(row[side]))
    for value in plan.get("protected", []):
        if not compact(value) or compact(value) not in compact("\n".join(b)):
            flag("protected_" + digest(value)[:16], value, True)
    if plan.get("filename") and out.name != plan["filename"]:
        flag("filename", plan["filename"], True)
    glossary = definitions("\n".join(source_order or a))
    declared = plan.get("terms", {})
    candidates = set(
        re.findall(r"(?<![A-Za-z0-9])(" + ACRONYM + r")s?(?![A-Za-z0-9])", " ".join(b))
    )
    unknown = sorted(candidates - glossary.keys() - declared.keys())
    if unknown:
        flag("other_abbreviations", unknown)

    summary = {}
    for key in sorted(glossary.keys() | declared.keys()):
        item = declared.get(key, {})
        if key in declared and (
            not key.strip()
            or not isinstance(item, dict)
            or item.keys() - {"exempt", "full", "target"}
        ):
            raise ValueError("Invalid term record: " + key)
        if item.get("exempt"):
            summary[key] = ["exempt", item["exempt"]]
            continue
        if key in declared and not (
            item.get("full", "").strip() and item.get("target", "").strip()
        ):
            raise ValueError("Declared terms require full and target: " + key)
        full = item.get("full", glossary.get(key, ""))
        if not full:
            raise ValueError("Missing expansion for " + key)
        state, page, context = first_use(
            ordered or b, key, full, item.get("target", "")
        )
        if key not in declared and state != "defined" and full.endswith("s"):
            state, page, context = first_use(ordered or b, key, full[:-1])
        if ordered and key in declared:
            raw_state, raw_page, raw_context = first_use(
                b, key, full, item.get("target", "")
            )
            if raw_state != state:
                flag("reading_order_" + key, [raw_page, raw_context])
        if ordered and page:
            page = anchors[page - 1].get("target_page", 1)
        summary[key] = [state, page, full, context]
        if state != "defined":
            flag("term_" + key, summary[key], key in declared)
    if not declared:
        flag(
            "glossary",
            "Verify inferred definitions and record missing terms or exclusions",
        )
    for n, text in enumerate(b, 1):
        source = a[n - 1] if n <= len(a) else ""
        prefix = f"p{n}_"
        if re.search(r"(?:\{\{(?:MATH|EQ|FIG|TERM)_?\d+\}\}|__EZ2R_\w+__)", text):
            flag(prefix + "placeholder", "Unrestored placeholder", True)
        bad = sorted(
            {
                ord(c)
                for c in text
                if c == "\ufffd" or (ord(c) < 32 and c not in "\r\n\t")
            }
        )
        if bad:
            flag(prefix + "glyphs", bad)
        if source.strip() and not text.strip():
            flag(prefix + "text_lost", "Text layer disappeared")
        if len(source) > 500 and len(compact(text)) < 0.13 * len(compact(source)):
            flag(prefix + "short", "Low text coverage")
        pairs = {
            x: text.count(x) - text.count(y)
            for x, y in ["（）", "“”", "[]", "()", "《》", "「」", "{}", "【】"]
            if text.count(x) != text.count(y)
        }
        if pairs:
            flag(prefix + "pairs", pairs)
        if len(a) == len(b):
            for name, rx in [
                ("numbers", r"\d+(?:\.\d+)?"),
                ("citations", r"\[\d+(?:[-,–]\d+)*\]"),
                ("equations", r"\(\d{1,4}[a-z]?\)"),
                (
                    "identifiers",
                    r"(?<![\w.+-])[\w.+-]{1,128}@[\w.-]{1,255}\.\w+|10\.\d{4,9}/[-._;()/:A-Za-z0-9]+",
                ),
                (
                    "units",
                    r"(?<![A-Za-z])(?:[kMGμm]?W[h]?|[km]?V|Hz|GHz|kVA|MPa|kg|GB|MW|%|‰|℃|±|≤|≥|−)(?![A-Za-z])",
                ),
            ]:
                before, r = (Counter(re.findall(rx, norm(t))) for t in (source, text))
                if before != r:
                    flag(
                        prefix + name,
                        dict(missing=dict(before - r), added=dict(r - before)),
                    )
        original = compact(source)
        leftovers = [
            s
            for s in re.findall(r"(?<![A-Za-z])(?:[A-Za-z]+[ \t]+){5,}[A-Za-z]+", text)
            if compact(s) in original
        ]
        if leftovers:
            flag(prefix + "unchanged", leftovers[:12])
        if re.search(r"[\u3400-\u9fff]", text):
            residual = re.findall(r"(?m)^\s*([a-z]{5,}[.:;!?])\s*$", text)
            if residual:
                flag(prefix + "fragments", residual)
        repeated = Counter(norm(s) for s in text.splitlines() if len(norm(s)) >= 32)
        duplicates = [s for s, k in repeated.items() if k > 1 and source.count(s) < k]
        if duplicates:
            flag(prefix + "duplicates", duplicates)
        if not B:
            continue
        profile = B[n - 1]
        for feature in ["overflow", "overlap"]:
            if profile[feature]:
                flag(prefix + feature, profile[feature][:20])
        for name, threshold in plan.get("layout", {}).items():
            metric = {"min_size": "size", "min_leading": "leading", "max_gap": "blank"}[
                name
            ]
            actual = profile[metric]
            failed = actual > threshold if name == "max_gap" else actual < threshold
            if failed:
                flag(prefix + name, [actual, threshold])
        if profile["blank"] > 0.22:
            flag(prefix + "gap", profile["blank"])
        if 0 < profile["size"] < 8 or 0 < profile["leading"] < profile["size"] * 0.96:
            flag(prefix + "legibility", [profile["size"], profile["leading"]])
        if n <= len(A):
            prev = A[n - 1]
            for feature in ("geometry", "images", "links"):
                if prev[feature] != profile[feature]:
                    flag(prefix + feature, "Compare source and target inventories")
            if profile["empty_links"] > prev["empty_links"]:
                flag(prefix + "link_position", profile["empty_links"])
            if prev["bold"] and not profile["bold"]:
                flag(prefix + "lost_bold", prev["bold"])

            def signatures(items):
                return Counter((s[0], s[1]) for s in items if len(s[0]) <= 8)

            lost = signatures(prev["math"]) - signatures(profile["math"])
            if lost:
                flag(prefix + "math_runs", [[*k, v] for k, v in sorted(lost.items())])
    if (
        A
        and B
        and any(p["math"] for p in A)
        and not (plan.get("math") or plan.get("regions"))
    ):
        flag(
            "missing_math_map",
            "Check all candidate math runs and supply paired crops or evidence that runs are prose",
        )
    for j, item in enumerate(plan.get("math", [])):
        if not A or not B:
            raise ValueError("Math rectangles require PDF pairs")

        def runs(profiles, side):
            import pymupdf as fitz

            n = item[side + "_page"]
            if type(n) is not int or not 1 <= n <= len(profiles):
                raise ValueError("Invalid math page")
            box = fitz.Rect(item[side + "_rect"])
            if box.is_empty or not fitz.Rect(profiles[n - 1]["geometry"][0]).contains(
                box
            ):
                raise ValueError("Invalid math rectangle")
            return [
                v
                for v in profiles[n - 1]["math"]
                if box.contains((fitz.Rect(v[-1]).tl + fitz.Rect(v[-1]).br) * 0.5)
            ]

        x, y = runs(A, "source"), runs(B, "target")

        def relative(items):
            if not items:
                return []
            height = max(v[3] for v in items) or 1
            return [
                [
                    v[0],
                    v[1],
                    round(v[3] / height, 1),
                    round((v[-1][1] - items[0][-1][1]) / height, 1),
                ]
                for v in items
            ]

        if not x or relative(x) != relative(y):
            flag("math_" + str(j), [item, relative(x), relative(y)])
    for j, item in enumerate(plan.get("regions", [])):
        import pymupdf as fitz

        if not A or not B:
            raise ValueError("Protected PDF regions require two PDFs")

        def sample(path, side):
            with fitz.open(path) as doc:
                n = item[side + "_page"]
                if type(n) is not int or not 1 <= n <= len(doc):
                    raise ValueError("Invalid region page")
                p = doc[n - 1]
                r = fitz.Rect(item[side + "_rect"])
                if r.is_empty or not p.rect.contains(r):
                    raise ValueError("Invalid region")
                pm = p.get_pixmap(clip=r, matrix=fitz.Matrix(2, 2), annots=False)
                return pm.width, pm.height, hashlib.sha256(pm.samples).hexdigest()

        if sample(src, "source") != sample(out, "target"):
            flag("region_" + str(j), item, True)
    return dict(
        version=2,
        plan=digest(plan),
        terms=summary,
        anchors=len(ids),
        source=A,
        target=B,
        review=issues,
        blocking=errors,
    )
