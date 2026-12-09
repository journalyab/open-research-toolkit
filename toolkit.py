"""Offline scholarly identifier and journal metadata checks. Python 3.9+."""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

VERSION = '0.1.0'
DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
FIELDS = ('title', 'issn', 'eissn', 'publisher', 'website')


def normalize_issn(value):
    s = str(value).strip().translate(DIGITS).upper()
    s = re.sub(r'^ISSN\s*:?\s*', '', s)
    if not re.fullmatch(r'[0-9]{4}[ -]?[0-9]{3}[0-9X]', s):
        raise ValueError('invalid ISSN format')
    s = s.replace('-', '').replace(' ', '')
    if s == '00000000':
        raise ValueError('all-zero identifier is not accepted')
    total = sum(int(c) * w for c, w in zip(s[:7], range(8, 1, -1)))
    check = (11 - total % 11) % 11
    if s[7] != ('X' if check == 10 else str(check)):
        raise ValueError('invalid ISSN check digit')
    return s[:4] + '-' + s[4:]


def normalize_doi(value):
    """Conservative syntax screening, not proof of registration or resolution."""
    s = str(value).strip()
    s = re.sub(r'^doi\s*:\s*', '', s, flags=re.I)
    if re.match(r'^https?://', s, re.I):
        p = urlsplit(s)
        if p.netloc.lower() not in ('doi.org', 'dx.doi.org'):
            raise ValueError('not a DOI resolver URL')
        if p.query or p.fragment:
            raise ValueError('ambiguous resolver URL: remove query/fragment or supply raw DOI')
        s = unquote(p.path[1:], errors='strict')
    if not re.fullmatch(r'10\.[0-9]+(?:\.[0-9]+)*/[^\s]+', s) or any(not c.isprintable() for c in s):
        raise ValueError('DOI outside supported syntax')
    return s.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'))


def audit_csv(path):
    issues, records, index = [], [], defaultdict(set)
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError('CSV requires unique column names')
        missing = sorted(set(FIELDS) - set(reader.fieldnames))
        if missing:
            raise ValueError('missing CSV columns: ' + ', '.join(missing))
        for row_id, row in enumerate(reader, 1):
            if None in row or any(row[k] is None for k in FIELDS):
                raise ValueError(f'wrong field count at record {row_id}')
            entry = {k: row[k].strip() for k in FIELDS}
            entry['record'] = row_id
            def issue(code, field):
                issues.append({'record': row_id, 'code': code, 'field': field})
            for k in ('title', 'publisher', 'website'):
                if not entry[k]:
                    issue('missing_field', k)
            if not entry['issn'] and not entry['eissn']:
                issue('missing_identifier', 'issn/eissn')
            for k in ('issn', 'eissn'):
                if entry[k]:
                    try:
                        entry[k] = normalize_issn(entry[k])
                        index[entry[k]].add(row_id)
                    except ValueError:
                        issue('invalid_identifier', k)
            if entry['website']:
                try:
                    p = urlsplit(entry['website'])
                    if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password or any(c.isspace() for c in entry['website']):
                        raise ValueError()
                except ValueError:
                    issue('invalid_website_format', 'website')
            records.append(entry)
    duplicates = [{'issn': k, 'records': sorted(v)} for k, v in sorted(index.items()) if len(v) > 1]
    return {'version': VERSION, 'record_count': len(records), 'issue_count': len(issues), 'issues': issues, 'duplicate_candidates': duplicates, 'records': records, 'scope': 'offline syntax and completeness checks; not verification of identity, assignment, indexing, accreditation or quality'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version', action='version', version=VERSION)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('issn', 'doi'):
        sub.add_parser(name).add_argument('value')
    audit = sub.add_parser('audit')
    audit.add_argument('csv_file', type=Path)
    audit.add_argument('-o', '--output', type=Path)
    a = p.parse_args(argv)
    try:
        if a.command == 'issn':
            print(normalize_issn(a.value))
        elif a.command == 'doi':
            print(normalize_doi(a.value))
        else:
            if a.output and a.output.resolve() == a.csv_file.resolve():
                raise ValueError('output must not overwrite input')
            result = json.dumps(audit_csv(a.csv_file), ensure_ascii=False, indent=2) + '\n'
            if a.output:
                with a.output.open('x', encoding='utf-8') as f:
                    f.write(result)
            else:
                print(result, end='')
    except (ValueError, OSError, csv.Error, UnicodeError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
