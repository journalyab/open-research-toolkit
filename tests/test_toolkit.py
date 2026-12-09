import unittest
import tempfile
from pathlib import Path
from toolkit import normalize_issn, normalize_doi, audit_csv, main

ROOT = Path(__file__).resolve().parents[1]

class IdentifierTests(unittest.TestCase):
    def test_issn_valid(self): self.assertEqual(normalize_issn('12345679'), '1234-5679')
    def test_issn_x(self): self.assertEqual(normalize_issn('2434-561x'), '2434-561X')
    def test_issn_persian(self): self.assertEqual(normalize_issn('۱۲۳۴-۵۶۷۹'), '1234-5679')
    def test_issn_bad_check(self):
        with self.assertRaises(ValueError): normalize_issn('1234-5678')
    def test_issn_zero(self):
        with self.assertRaises(ValueError): normalize_issn('0000-0000')
    def test_issn_bad_format(self):
        with self.assertRaises(ValueError): normalize_issn('1234--5679')
    def test_doi_raw(self): self.assertEqual(normalize_doi('DOI:10.1234/AbC'), '10.1234/abc')
    def test_doi_url(self): self.assertEqual(normalize_doi('https://doi.org/10.1234/A%2FB'), '10.1234/a/b')
    def test_doi_not_resolver(self):
        with self.assertRaises(ValueError): normalize_doi('https://example.org/10.1234/a')
    def test_doi_bad(self):
        with self.assertRaises(ValueError): normalize_doi('10.1234/')
    def test_doi_query(self):
        with self.assertRaises(ValueError): normalize_doi('https://doi.org/10.1234/a?b=1')
    def test_doi_unicode(self): self.assertEqual(normalize_doi('10.1234/Ä'), '10.1234/Ä')

class AuditTests(unittest.TestCase):
    def test_sample(self):
        a = audit_csv(ROOT/'examples/journals.csv')
        self.assertEqual(a['record_count'], 4)
        self.assertEqual(a['duplicate_candidates'], [{'issn':'1234-5679','records':[1,2]}])
        self.assertEqual(a['issue_count'], 6)
    def test_missing_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv'; p.write_text('title\nA\n')
            with self.assertRaises(ValueError): audit_csv(p)
    def test_bad_rows(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv'; p.write_text('title,issn,eissn,publisher,website\nA,B\n')
            with self.assertRaises(ValueError): audit_csv(p)
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'out.json'; p.write_text('keep')
            self.assertEqual(main(['audit',str(ROOT/'examples/journals.csv'),'-o',str(p)]),2)
            self.assertEqual(p.read_text(),'keep')

if __name__=='__main__': unittest.main()
