#!/usr/bin/env python3
"""Plan title-based source/translation filenames without modifying any files.

Supply the verified title and the target-language version label separately.
Use --keep-source-name for attachments and other sources that must keep their path.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

SAFE_CHARACTERS = str.maketrans({
    ':': '：', '?': '？', '/': '／', '\\': '＼', '*': '＊',
    '"': '＂', '<': '＜', '>': '＞', '|': '｜',
})
RESERVED = {'CON', 'PRN', 'AUX', 'NUL',
            *(f'COM{i}' for i in range(1, 10)),
            *(f'LPT{i}' for i in range(1, 10))}


def safe_component(text):
    text = unicodedata.normalize('NFC', text)
    if any(ord(c) < 32 and c not in '\t\r\n' for c in text):
        raise ValueError('A filename component contains a control character.')
    text = re.sub(r'\s+', ' ', text).strip().translate(SAFE_CHARACTERS).rstrip(' .')
    if not text or text in {'.', '..'}:
        raise ValueError('A nonempty verified title/version label is required.')
    if text.split('.')[0].upper() in RESERVED:
        raise ValueError('The title is a Windows reserved name; choose an explicit safe filename.')
    return text


def validate_length(name, platform):
    units = len(name.encode('utf-16-le')) // 2 if platform == 'windows' else len(name.encode('utf-8'))
    if units > 255:
        raise ValueError('The full filename exceeds a common filesystem component limit; '
                         'choose an explicit shorter filename rather than silently truncating the title.')


def conflict(destination, source=None):
    if not destination.exists():
        return 'absent'
    if source is not None and destination.resolve() == source.resolve():
        return 'same_path'
    if not destination.is_file():
        return 'existing_nonfile'
    if source is not None:
        digest = lambda p: hashlib.sha256(p.read_bytes()).digest()
        return 'identical_file_exists' if digest(source) == digest(destination) else 'different_file_exists'
    return 'existing_file_requires_review'


def plan(source, title, version_label, output_extension=None, output_dir=None, platform=None,
         *, keep_source_name=False):
    source = Path(source).resolve()
    if not source.is_file():
        raise ValueError('The supplied source file does not exist.')
    platform = platform or ('windows' if sys.platform.startswith('win') else 'posix')
    if platform not in {'windows', 'posix'}:
        raise ValueError('Platform must be windows or posix.')
    base, label = safe_component(title), safe_component(version_label)
    marker = f'（{label}）'
    suffix = source.suffix
    extension = output_extension if output_extension is not None else suffix
    if extension and not re.fullmatch(r'\.[A-Za-z0-9]+', extension):
        raise ValueError('Output extension must be a simple extension such as .pdf or .docx.')
    source_name = source.name if keep_source_name else base + suffix
    target_name = base + marker + extension
    validate_length(source_name, platform)
    validate_length(target_name, platform)
    original_destination = source.with_name(source_name)
    output_directory = Path(output_dir).resolve() if output_dir else source.parent
    target_destination = output_directory / target_name
    return {
        'operation': 'plan_only',
        'source_current': str(source),
        'source_destination': str(original_destination),
        'source_rename_needed': original_destination != source,
        'source_destination_status': conflict(original_destination, source),
        'translation_destination': str(target_destination),
        'translation_destination_status': conflict(target_destination),
        'version_label': label,
        'title': title,
        'filesystem_rules': platform,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--title', required=True, help='Verified title in its original language')
    parser.add_argument('--version-label', required=True, help='Natural version label in the selected target language')
    parser.add_argument('--output-extension', help='Preserve the source extension by default')
    parser.add_argument('--output-dir')
    parser.add_argument('--keep-source-name', action='store_true',
                        help='Keep the current source filename and path in the plan')
    parser.add_argument('--platform', choices=['windows', 'posix'])
    args = parser.parse_args()
    try:
        result = plan(args.source, args.title, args.version_label,
                      args.output_extension, args.output_dir, args.platform,
                      keep_source_name=args.keep_source_name)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
