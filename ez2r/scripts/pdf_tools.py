#!/usr/bin/env python3
"""Read-only layout inspection and PDF QA; this tool does not translate prose."""
import argparse
import collections
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import fitz
    from PIL import Image, ImageChops, ImageDraw, ImageStat
except ImportError as exc:
    raise SystemExit("Requires PyMuPDF and Pillow in the selected Python environment: " + str(exc))


def selected_pages(spec, count):
    if not spec:
        return list(range(count))
    pages = set()
    for part in spec.split(','):
        ends = part.strip().split('-')
        if len(ends) == 1:
            start = stop = int(ends[0])
        elif len(ends) == 2:
            start, stop = map(int, ends)
        else:
            raise ValueError('Use 1-based page numbers, for example 1,3-5')
        if not (1 <= start <= stop <= count):
            raise ValueError('Page range outside document: ' + part)
        pages.update(range(start - 1, stop))
    return sorted(pages)


def valid_rect(values, page):
    rect = fitz.Rect(values) if values is not None else page.rect
    if not all(math.isfinite(v) for v in rect) or rect.is_empty:
        raise ValueError('Region must have finite coordinates and positive area')
    if not page.rect.contains(rect):
        raise ValueError('Region must be inside the rendered page rectangle')
    return rect


def save_report(data, path=None):
    if path:
        dest = Path(path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'status': data.get('status', 'recorded'), 'report': str(dest.resolve())}))
    else:
        print(json.dumps(data, ensure_ascii=True, indent=2))


def geometry(page):
    return {'page_rect': list(page.rect), 'media_box': list(page.mediabox),
            'crop_box': list(page.cropbox), 'rotation': page.rotation}


def inspect_pdf(args):
    fitz.TOOLS.mupdf_warnings()
    result = {'file': str(Path(args.pdf).resolve()), 'sha256': hashlib.sha256(Path(args.pdf).read_bytes()).hexdigest(),
              'blocks_are_not_logical_paragraphs': True,
              'coordinate_note': 'Text/image bboxes use PyMuPDF unrotated coordinates; normalize rotation when mapping rendered regions.',
              'pages': []}
    with fitz.open(args.pdf) as doc:
        result['page_count'] = len(doc)
        for pn in selected_pages(args.pages, len(doc)):
            page = doc[pn]
            item = {'page': pn + 1, **geometry(page), 'blocks': [], 'images': [], 'vector_paths': []}
            flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
            for bi, block in enumerate(page.get_text('dict', flags=flags)['blocks']):
                if block['type'] != 0:
                    continue
                lines = []
                for line in block['lines']:
                    spans = []
                    for span in line['spans']:
                        font, flag = span['font'], span['flags']
                        spans.append({'text': span['text'], 'bbox': list(span['bbox']),
                                      'origin': list(span['origin']), 'font': font, 'size': span['size'],
                                      'flags': flag, 'bold': bool(flag & 16 or re.search('Bold|Medi', font)),
                                      'italic': bool(flag & 2 or re.search('Ital|Obli', font)),
                                      'math_font_hint': bool(re.search('Math|CMMI|CMSY|CMEX|STIX|Symbol', font))})
                    lines.append({'bbox': list(line['bbox']), 'direction': list(line['dir']), 'spans': spans})
                item['blocks'].append({'id': f'p{pn+1:04d}-b{bi+1:04d}', 'bbox': list(block['bbox']), 'lines': lines})
            for image in page.get_image_info():
                item['images'].append({key: list(image[key]) if key == 'bbox' else image[key]
                                       for key in ['bbox', 'width', 'height', 'colorspace', 'bpc'] if key in image})
            for path in page.get_drawings():
                item['vector_paths'].append({'bbox': list(path['rect']), 'type': path['type'],
                                             'width': path.get('width'), 'color': path.get('color'), 'fill': path.get('fill')})
            result['pages'].append(item)
        result['repaired_on_open'] = doc.is_repaired
    result['renderer_warnings'] = fitz.TOOLS.mupdf_warnings()
    save_report(result, args.json)
    return 0


def render_pdf(args):
    if not (0 < args.dpi <= 1200):
        raise ValueError('DPI must be positive and no greater than 1200')
    directory = Path(args.out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    outputs = []
    with fitz.open(args.pdf) as doc:
        for pn in selected_pages(args.pages, len(doc)):
            page = doc[pn]
            clip = valid_rect(args.rect, page)
            dest = directory / f'p{pn+1:04d}.png'
            page.get_pixmap(matrix=fitz.Matrix(args.dpi / 72, args.dpi / 72), clip=clip,
                            colorspace=fitz.csRGB, alpha=False).save(dest)
            outputs.append(str(dest.resolve()))
    print(json.dumps({'rendered_pages': len(outputs), 'files': outputs}))
    return 0


def scan_pdf(path):
    fitz.TOOLS.mupdf_warnings()
    result = {'file': str(Path(path).resolve()), 'pages': [], 'glyph_signals': [], 'render_errors': []}
    texts = []
    with fitz.open(path) as doc:
        result['page_count'] = len(doc)
        result['repaired_on_open'] = doc.is_repaired
        for pn, page in enumerate(doc):
            text = page.get_text()
            texts.append(text)
            bad = sorted({f'U+{ord(c):04X}' for c in text
                          if c == '\ufffd' or (ord(c) < 32 and c not in '\n\r\t')})
            if bad:
                result['glyph_signals'].append({'page': pn + 1, 'codepoints': bad})
            fonts = collections.Counter()
            for block in page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
                if block['type'] == 0:
                    for line in block['lines']:
                        for span in line['spans']:
                            fonts[(span['font'], span['flags'])] += len(span['text'])
            result['pages'].append({'page': pn + 1, **geometry(page), 'text_characters': len(text),
                                    'fonts': [{'font': font, 'flags': flags, 'characters': n}
                                              for (font, flags), n in fonts.items()]})
            try:
                page.get_pixmap(matrix=fitz.Matrix(.5, .5), colorspace=fitz.csRGB, alpha=False)
            except Exception as exc:
                result['render_errors'].append({'page': pn + 1, 'error': str(exc)})
    result['renderer_warnings'] = fitz.TOOLS.mupdf_warnings()
    return result, '\n'.join(texts)


def check_pdf(args):
    source, _ = scan_pdf(args.source)
    output, text = scan_pdf(args.output)
    errors = []
    if source['page_count'] != output['page_count']:
        errors.append({'kind': 'page_count_changed'})
    for a, b in zip(source['pages'], output['pages']):
        for key in ['page_rect', 'media_box', 'crop_box']:
            if any(abs(x-y) > .1 for x, y in zip(a[key], b[key])):
                errors.append({'kind': 'geometry_changed', 'page': b['page'], 'field': key})
        if a['rotation'] != b['rotation']:
            errors.append({'kind': 'rotation_changed', 'page': b['page']})
        if a['text_characters'] > 0 and b['text_characters'] == 0:
            errors.append({'kind': 'extractable_text_disappeared', 'page': b['page']})
    if output['repaired_on_open'] and not source['repaired_on_open']:
        errors.append({'kind': 'output_needed_pdf_repair'})
    errors.extend({'kind': 'unresolved_glyph_signal', **item} for item in output['glyph_signals'])
    errors.extend({'kind': 'render_error', **item} for item in output['render_errors'])
    compact = re.sub(r'\s+', '', text)
    for expected in args.expect_text:
        if re.sub(r'\s+', '', expected) not in compact:
            errors.append({'kind': 'expected_text_missing', 'text': expected})
    result = {'status': 'automated_pass' if not errors else 'needs_review', 'errors': errors,
              'manual_review_required': ['translation coverage and meaning', 'paragraph flow and whitespace',
                                         'math and font emphasis', 'figures and table geometry', 'punctuation and glyph appearance'],
              'warning_note': 'Warnings are retained for comparison with the source; a pass is not publication or translation approval.',
              'source': source, 'output': output}
    save_report(result, args.json)
    return 1 if errors else 0


def fresh_render(pdf, page, rect, dpi, directory):
    cmd = [sys.executable, '-X', 'utf8', str(Path(__file__).resolve()), 'render', str(pdf),
           '--pages', str(page), '--out-dir', str(directory), '--dpi', str(dpi)]
    if rect is not None:
        cmd += ['--rect', *map(str, rect)]
    run = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    if run.returncode:
        raise RuntimeError(run.stderr or run.stdout)
    return directory / f'p{page:04d}.png'


def compare_pdf(args):
    with fitz.open(args.before) as a, fitz.open(args.after) as b:
        if not 1 <= args.page <= min(len(a), len(b)):
            raise ValueError('Page outside one of the documents')
        pa, pb = a[args.page-1], b[args.page-1]
        if list(pa.rect) != list(pb.rect) or pa.rotation != pb.rotation:
            raise ValueError('Pixel comparison needs matching page geometry and rotation')
        region = valid_rect(args.rect, pa)
        valid_rect(list(region), pb)
        for rect in args.allow_rect:
            valid_rect(rect, pa)
    work_dir = Path(args.work_dir or Path.cwd()).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='paper-zh-compare-', dir=work_dir) as temp:
        temp = Path(temp)
        p1 = fresh_render(args.before, args.page, list(region), args.dpi, temp/'before')
        p2 = fresh_render(args.after, args.page, list(region), args.dpi, temp/'after')
        with Image.open(p1) as first, Image.open(p2) as second:
            if first.size != second.size:
                raise ValueError('Rendered dimensions differ')
            diff = ImageChops.difference(first.convert('RGB'), second.convert('RGB'))
            mean = sum(ImageStat.Stat(diff).mean) / 3
            raw_bbox = diff.getbbox()
            scale = args.dpi/72
            raster_x0 = math.floor(region.x0*scale)
            raster_y0 = math.floor(region.y0*scale)
            for allowed in args.allow_rect:
                r = fitz.Rect(allowed) & region
                if r.is_empty:
                    continue
                pixel = (math.floor(r.x0*scale)-raster_x0, math.floor(r.y0*scale)-raster_y0,
                         math.ceil(r.x1*scale)-raster_x0, math.ceil(r.y1*scale)-raster_y0)
                # PIL paste uses an exclusive right/bottom boundary.
                diff.paste((0, 0, 0), pixel)
            unexpected = diff.getbbox()
            if args.diff_png:
                Path(args.diff_png).parent.mkdir(parents=True, exist_ok=True)
                diff.save(args.diff_png)
            result = {'status': 'automated_pass' if unexpected is None else 'unexpected_pixel_change',
                      'page': args.page, 'region': list(region), 'dpi': args.dpi,
                      'mean_absolute_rgb_difference': mean, 'all_changes_bbox_pixels': raw_bbox,
                      'unexpected_changes_bbox_pixels': unexpected, 'allowed_regions': args.allow_rect,
                      'manual_review_required': True}
    save_report(result, args.json)
    return 1 if unexpected is not None else 0


def check_rule(args):
    if args.x1 <= args.x0 or args.band <= 0 or args.dpi <= 0 or args.min_ink <= 0 or not 0 <= args.threshold <= 255:
        raise ValueError('Invalid horizontal-rule coordinates, band, DPI or threshold')
    with fitz.open(args.pdf) as doc:
        if not 1 <= args.page <= len(doc):
            raise ValueError('Page outside document')
        page = doc[args.page-1]
        rect = valid_rect((args.x0, args.y-args.band, args.x1, args.y+args.band), page)
        pix = page.get_pixmap(matrix=fitz.Matrix(args.dpi/72, args.dpi/72), clip=rect,
                              colorspace=fitz.csRGB, alpha=False)
    gray = Image.frombytes('RGB', (pix.width, pix.height), pix.samples).convert('L')
    # Each interior x-column must contain a visible part of the horizontal rule.
    columns = [[gray.getpixel((x, y)) for y in range(gray.height)] for x in range(1, gray.width-1)]
    # A white overlay can leave a faint anti-aliased fringe. Merely finding
    # one dark pixel would incorrectly call that damaged border continuous.
    ink = [sum((255-value)/255 for value in values)*72/args.dpi for values in columns]
    dark = [min(values) < args.threshold and mass >= args.min_ink for values,mass in zip(columns,ink)]
    if not dark:
        raise ValueError('Rule interval too small to sample')
    gaps = []
    start = None
    for i, covered in enumerate(dark + [True]):
        if not covered and start is None:
            start = i
        elif covered and start is not None:
            gaps.append([args.x0 + (start+1)*72/args.dpi, args.x0 + (i+1)*72/args.dpi])
            start = None
    result = {'status': 'automated_pass' if not gaps else 'rule_has_gaps', 'page': args.page,
              'line': [args.x0, args.y, args.x1, args.y], 'covered_fraction': sum(dark)/len(dark),
              'gaps_x_points': gaps, 'band_half_height_points': args.band,
              'minimum_required_ink_points': args.min_ink, 'minimum_observed_ink_points': min(ink),
              'note': 'Use only for a known continuous horizontal rule; inspect the rendered table too.'}
    save_report(result, args.json)
    return 1 if gaps else 0


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest='command', required=True)
    inspect = subs.add_parser('inspect'); inspect.add_argument('pdf'); inspect.add_argument('--json', required=True)
    inspect.add_argument('--pages'); inspect.set_defaults(handler=inspect_pdf)
    render = subs.add_parser('render'); render.add_argument('pdf'); render.add_argument('--out-dir', required=True)
    render.add_argument('--pages'); render.add_argument('--rect', type=float, nargs=4)
    render.add_argument('--dpi', type=float, default=144); render.set_defaults(handler=render_pdf)
    check = subs.add_parser('check'); check.add_argument('source'); check.add_argument('output')
    check.add_argument('--json'); check.add_argument('--expect-text', action='append', default=[])
    check.set_defaults(handler=check_pdf)
    compare = subs.add_parser('compare'); compare.add_argument('before'); compare.add_argument('after')
    compare.add_argument('--page', type=int, required=True); compare.add_argument('--rect', type=float, nargs=4)
    compare.add_argument('--allow-rect', type=float, nargs=4, action='append', default=[])
    compare.add_argument('--dpi', type=float, default=144); compare.add_argument('--json'); compare.add_argument('--diff-png')
    compare.add_argument('--work-dir', help='Writable parent for temporary renders; defaults to the current working directory')
    compare.set_defaults(handler=compare_pdf)
    rule = subs.add_parser('rule'); rule.add_argument('pdf'); rule.add_argument('--page', type=int, required=True)
    rule.add_argument('--x0', type=float, required=True); rule.add_argument('--x1', type=float, required=True)
    rule.add_argument('--y', type=float, required=True); rule.add_argument('--band', type=float, default=.75)
    rule.add_argument('--dpi', type=float, default=216); rule.add_argument('--threshold', type=int, default=200)
    rule.add_argument('--min-ink', type=float, default=.15, help='Minimum integrated darkness in PDF points; lower only for known hairlines')
    rule.add_argument('--json'); rule.set_defaults(handler=check_rule)
    return p


def main():
    args = parser().parse_args()
    inputs = {Path(getattr(args, name)).resolve() for name in ['pdf', 'source', 'output', 'before', 'after']
              if getattr(args, name, None)}
    for name in ['json', 'diff_png']:
        value = getattr(args, name, None)
        if value and Path(value).resolve() in inputs:
            raise ValueError('A report or image must not overwrite an input PDF')
    return args.handler(args)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        sys.exit(2)
