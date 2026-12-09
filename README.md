# JournalYab Open Research Toolkit

**JY-RR-11 | v0.1.0** · [راهنمای فارسی](README.fa.md)

An offline, dependency-free Python toolkit for preliminary scholarly identifier screening and journal metadata quality assessment. Intended for researchers, academic librarians and bibliometric analysts preparing a journal dataset for review.

## Quick start

Requires Python 3.9 or later. Run from this directory; no API key or installation is required.

```sh
python toolkit.py issn 12345679
python toolkit.py doi 'https://doi.org/10.1234/Example'
python toolkit.py audit examples/journals.csv -o report.json
python -m unittest discover -s tests -v
```

The first command returns `1234-5679`; the second returns `10.1234/example`. These are illustrative identifiers, not verified registrations. The example audit reports four synthetic records, six field-level issues and one duplicate-candidate group. It does not merge or delete records. Use a new output filename; existing files are not overwritten.

## Input and output

UTF-8 CSV with headers `title,issn,eissn,publisher,website`. At least one ISSN field is expected per record; missing fields are flagged for review, not assumed false. Extra columns are ignored. Record numbers are one-based data-row positions, excluding the header. JSON output contains normalized records, field-level issues and possible duplicates, grouped by the same checksum-valid identifier across either ISSN column. The website check assesses URL shape only. Do not publish reports containing private data.

ISSN normalization supports ASCII, Persian and Arabic-Indic digits and checks the modulo-11 checksum. DOI screening accepts common raw and resolver forms, decodes percent escapes in resolver paths and normalizes ASCII case; it is deliberately not a full DOI grammar validator. Ambiguous resolver URLs with queries or fragments require manual review.

## Evidence workflow

1. Run the offline audit.
2. Review duplicate candidates rather than merging automatically.
3. Independently check the official journal, publisher and appropriate registry or index.
4. Record each claim and observation in `examples/evidence-log.csv` (blank template). Use UTC timestamps, source URLs and a decision reason. Suggested statuses: Confirmed, Historical Only, Not Found, Contradicted, Conflict, Unresolved, Not Applicable.
5. Seek independent review for unresolved conflicts and record the next review date.

A syntactically valid identifier is not proof of registration, identity, current indexing, editorial quality or institutional accreditation. Missing values or records are not proof of invalidity. This is a preliminary tool, not a live verification service. No network calls are made. The supplied sample is synthetic and no proprietary journal database is included.

## References and supplementary resources

- [ISSN International Centre — What is an ISSN?](https://www.issn.org/understanding-the-issn/what-is-an-issn/) — identifier structure and check digit.
- [DOI Foundation — DOI Handbook](https://www.doi.org/doi-handbook/html/) — syntax and representation.
- [JournalYab scholarly journal directory](https://journalyab.com/listings/) — supplementary discovery resource; verify all claims against primary sources.
- [JournalYab](https://journalyab.com/) — publisher initiative and educational resources.

Related protocol: *A Reproducible Protocol for Scholarly Journal Identity Verification, Indexing Coverage and Evidence Documentation* (JY-RR-07), 2026. [DOI: 10.17504/protocols.io.8nlk5bx5wl5r/v1](https://doi.org/10.17504/protocols.io.8nlk5bx5wl5r/v1) (independent resolution not confirmed during preparation).

## Development and citation

See `CITATION.cff` for citation metadata. Generative AI assisted implementation and documentation. Independent human code review is recommended before use in research. The software is distributed under the [MIT license](LICENSE).
