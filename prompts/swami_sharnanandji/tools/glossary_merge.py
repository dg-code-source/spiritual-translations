#!/usr/bin/env python3
import argparse
import re
from datetime import datetime
from pathlib import Path

STEP_TO_MARKER = {
    '': '',
    'khari boli': '',
    'urdu': '`U`',
    'english': '`E`',
    'hinglish': '`H`',
}

SECTION_ALIASES = {
    'वेदान्त / अध्यात्म दर्शन': '### 1. वेदान्त / अध्यात्म दर्शन',
    'साधना / आध्यात्मिक अभ्यास': '### 2. साधना / आध्यात्मिक अभ्यास',
    'मन / बुद्धि / इन्द्रियाँ': '### 3. मन / बुद्धि / इन्द्रियाँ',
    'अनुभव / भावावस्था': '### 4. अनुभव / भावावस्था',
    'दर्शन / तर्क / नैतिकता': '### 5. दर्शन / तर्क / नैतिकता + शास्त्रीय संयोजक',
    'शास्त्रीय संयोजक': '### 5. दर्शन / तर्क / नैतिकता + शास्त्रीय संयोजक',
    'कर्म / कर्त्तव्य / आचरण': '### 6. कर्म / कर्त्तव्य / आचरण',
    'सामान्य कठिन शब्द': '### 7. सामान्य कठिन शब्द',
    'सांसारिक / भौतिक जीवन': '### 8. सांसारिक / भौतिक जीवन',
    'Retained / Preserved Terms': '### 9. Retained / Preserved Terms',
    'विशेष जटिल दार्शनिक पद': '### 10. विशेष जटिल दार्शनिक पद',
}

SECTION_ORDER = [
    '### 1. वेदान्त / अध्यात्म दर्शन',
    '### 2. साधना / आध्यात्मिक अभ्यास',
    '### 3. मन / बुद्धि / इन्द्रियाँ',
    '### 4. अनुभव / भावावस्था',
    '### 5. दर्शन / तर्क / नैतिकता + शास्त्रीय संयोजक',
    '### 6. कर्म / कर्त्तव्य / आचरण',
    '### 7. सामान्य कठिन शब्द',
    '### 8. सांसारिक / भौतिक जीवन',
    '### 9. Retained / Preserved Terms',
    '### 10. विशेष जटिल दार्शनिक पद',
]

TABLE_HEADER = '| शब्द | सरल हिंदी विकल्प | |\n|------|-----------------|--|\n'


def normalize_word(raw: str) -> str:
    raw = raw.strip().strip('"').strip("'")
    m = re.search(r'\(([^()]+)\)\s*$', raw)
    if m:
        inside = m.group(1).strip()
        if inside:
            return inside
    return raw


def normalize_step(step: str) -> str:
    key = step.strip().lower()
    if key not in STEP_TO_MARKER:
        raise ValueError(f'Unknown Ladder Step Used: {step}')
    return STEP_TO_MARKER[key]


def clean_section_name(name: str) -> str:
    name = name.strip()
    name = re.sub(r'^#+\s*', '', name)
    name = re.sub(r'^\d+\.\s*', '', name)
    return name.strip()


def parse_additions_markdown(text: str):
    additions = {}
    current_heading = None
    in_table = False

    for line in text.splitlines():
        stripped = line.strip()

        if stripped.startswith('### '):
            current_heading = clean_section_name(stripped)
            in_table = False
            continue

        if stripped.startswith('| मूल शब्द |'):
            in_table = True
            continue

        if in_table and stripped.startswith('|----------'):
            continue

        if in_table and stripped.startswith('|'):
            parts = [p.strip() for p in stripped.strip('|').split('|')]
            if len(parts) < 3:
                continue
            original, simple, step = parts[:3]
            if not original or original == 'मूल शब्द':
                continue
            additions.setdefault(current_heading, []).append({
                'word': normalize_word(original),
                'simple': simple,
                'marker': normalize_step(step),
                'raw_word': original,
            })
        elif stripped and not stripped.startswith('*') and not stripped.startswith('---'):
            in_table = False

    return additions


def ensure_section(text: str, heading: str) -> str:
    if heading in text:
        return text

    block = f'\n\n---\n\n{heading}\n\n{TABLE_HEADER}'

    try:
        idx = SECTION_ORDER.index(heading)
    except ValueError:
        text += block
        return text

    for later_heading in SECTION_ORDER[idx + 1:]:
        pos = text.find(later_heading)
        if pos != -1:
            insert_at = text.rfind('\n---', 0, pos)
            if insert_at == -1:
                insert_at = pos
            return text[:insert_at] + block + text[insert_at:]

    marker = '\n---\n\n*Last updated:'
    if marker in text:
        return text.replace(marker, block + marker, 1)

    return text + block


def get_section_slice(text: str, heading: str):
    start = text.find(heading)
    if start == -1:
        raise ValueError(f'Section not found: {heading}')

    next_positions = [text.find(h, start + len(heading)) for h in SECTION_ORDER if text.find(h, start + len(heading)) != -1]
    next_pos = min(next_positions) if next_positions else -1
    end = next_pos if next_pos != -1 else text.find('\n---\n\n*Last updated:')
    if end == -1:
        end = len(text)
    return start, end, text[start:end]


def existing_words_in_section(section_text: str):
    words = set()
    for line in section_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith('|'):
            continue
        parts = [p.strip() for p in stripped.strip('|').split('|')]
        if len(parts) < 2:
            continue
        word = parts[0]
        if word and word not in {'शब्द', '------'}:
            words.add(word)
    return words


def insert_rows_into_section(text: str, heading: str, rows):
    start, end, section = get_section_slice(text, heading)
    existing = existing_words_in_section(section)
    new_rows = []
    for row in rows:
        if row['word'] not in existing:
            new_rows.append(f"| {row['word']} | {row['simple']} | {row['marker']} |")
            existing.add(row['word'])

    if not new_rows:
        return text, []

    table_rows = list(re.finditer(r'^\| .*\| .*\| .*\|\s*$', section, flags=re.M))
    if table_rows:
        insert_at = start + table_rows[-1].end()
        block = '\n' + '\n'.join(new_rows)
        return text[:insert_at] + block + text[insert_at:], new_rows

    header_pos = section.find(TABLE_HEADER)
    if header_pos == -1:
        new_section = section.rstrip() + '\n\n' + TABLE_HEADER + '\n'.join(new_rows) + '\n'
        return text[:start] + new_section + text[end:], new_rows

    insert_at = start + header_pos + len(TABLE_HEADER)
    block = ''.join(row + '\n' for row in new_rows)
    return text[:insert_at] + block + text[insert_at:], new_rows


def recount_entries(text: str) -> int:
    count = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith('|'):
            continue
        parts = [p.strip() for p in stripped.strip('|').split('|')]
        if len(parts) < 2:
            continue
        if parts[0] in {'शब्द', '------'}:
            continue
        if parts[0] == 'टिप्पणी':
            continue
        count += 1
    return count


def update_metadata(text: str, total_entries: int) -> str:
    now = datetime.now().strftime('%B %Y')
    pattern = r'\*Last updated:.*?\| Total unique entries: ~\d+\*'
    replacement = f'*Last updated: {now} | Total unique entries: ~{total_entries}*'
    if re.search(pattern, text):
        return re.sub(pattern, replacement, text)
    return text.rstrip() + f'\n\n{replacement}\n'


def resolve_heading(section_name: str) -> str:
    cleaned = clean_section_name(section_name)
    if cleaned not in SECTION_ALIASES:
        raise ValueError(f'Unknown section name: {section_name}')
    return SECTION_ALIASES[cleaned]


def merge_glossary(glossary_text: str, additions_text: str):
    additions = parse_additions_markdown(additions_text)
    updated = glossary_text
    report = []

    for section_name, rows in additions.items():
        heading = resolve_heading(section_name)
        updated = ensure_section(updated, heading)
        updated, inserted_rows = insert_rows_into_section(updated, heading, rows)
        inserted_words = {re.split(r'\|', row)[1].strip() for row in inserted_rows}
        for row in rows:
            report.append({
                'section': heading,
                'word': row['word'],
                'raw_word': row['raw_word'],
                'added': row['word'] in inserted_words,
            })

    total_entries = recount_entries(updated)
    updated = update_metadata(updated, total_entries)
    return updated, report


def save_report(report, out_path: Path):
    lines = [
        '# Merge report',
        '',
        '| Section | Input word | Canonical word used | Added |',
        '|---|---|---|---|',
    ]
    for item in report:
        lines.append(f"| {item['section']} | {item['raw_word']} | {item['word']} | {'Yes' if item['added'] else 'No, already existed'} |")
    out_path.write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description='Merge new glossary words into an existing Markdown glossary.')
    parser.add_argument('--glossary', required=True, help='Path to existing glossary Markdown file')
    parser.add_argument('--additions', required=True, help='Path to Markdown file containing new words in table format')
    parser.add_argument('--output', required=True, help='Path to save updated glossary Markdown file')
    parser.add_argument('--report', help='Optional path to save merge report Markdown file')
    args = parser.parse_args()

    glossary_path = Path(args.glossary)
    additions_path = Path(args.additions)
    output_path = Path(args.output)
    report_path = Path(args.report) if args.report else output_path.with_name(output_path.stem + '_report.md')

    glossary_text = glossary_path.read_text(encoding='utf-8')
    additions_text = additions_path.read_text(encoding='utf-8')

    updated_text, report = merge_glossary(glossary_text, additions_text)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(updated_text, encoding='utf-8')
    save_report(report, report_path)

    print(f'Updated glossary written to: {output_path}')
    print(f'Report written to: {report_path}')
    print(f'Total processed rows: {len(report)}')
    print(f'New rows added: {sum(1 for x in report if x["added"])}')


if __name__ == '__main__':
    main()
