# Source Registry and Document Provenance

> **Methodological Status:** Additive retrospective provenance registry supplementing the frozen [source_manifest.json](../data/source_manifest.json). Neither `data/source_manifest.json` nor `data/benchmark_manifest.json` was modified. PDF SHA-256 checksums, file sizes, PDF metadata, and assurance details below were **recorded retrospectively** from the locally stored PDFs on `2026-12-04`; they were not captured inside `benchmark_manifest.json` at the time of the original October 2026 runs.

## 1. Corpus Overview and Geographic Scope Distinction

All four evaluated documents are FY2025 English-language corporate annual and sustainability reports published in March 2026 by **Swedish-headquartered multinational industrial groups** reporting under the EU Corporate Sustainability Reporting Directive (CSRD) and European Sustainability Reporting Standards (ESRS), as transposed into the Swedish Annual Accounts Act.

- **Headquarters vs. Operational Scope:** Corporate headquarters and legal registration for all four issuers are in Sweden (`Stockholm`, `Nacka`, `Sandviken`). However, reported operational and value-chain boundaries span global manufacturing, mining, sales, and supplier networks (e.g., Sandvik operations in `>150` countries; Epiroc revenues across developed and emerging mining markets; Alleima sales in `>80` countries and suppliers in nearly `60` countries; Boliden mines and smelters across Sweden, Finland, Ireland, Portugal, and Norway).
- **Non-Global-South Scope:** Because all four issuers are Nordic/European CSRD-regulated entities, this corpus **does not** represent Global South corporate or public-sector sustainability reporting ecosystems. Findings transfer strictly at the level of extraction and data-quality audit methodology.

---

## 2. Structured Source Registry (FY2025 Reports)

| Field | Sandvik AB (publ) | Epiroc AB (publ) | Alleima AB (publ) | Boliden AB (publ) |
| :--- | :--- | :--- | :--- | :--- |
| **Report ID** | `sandvik_2025` | `epiroc_2025` | `alleima_2025` | `boliden_2025` |
| **Publisher / Issuer** | Sandvik AB (publ), Corp. ID `556000-3468` | Epiroc AB (publ), Corp. ID `556041-2149` | Alleima AB (publ), Corp. ID `559224-1433` | Boliden AB (publ), Corp. ID `556051-4142` |
| **Headquarters** | Stockholm, Sweden (Box 510) | Nacka, Sweden (Sickla Industriväg 19) | Sandviken, Sweden (SE-811 81) | Stockholm, Sweden (Klarabergsviadukten 90) |
| **Operational Geography** | Global (>150 countries; ~43,000 suppliers in ~100 countries) | Global mining & infrastructure (~51% developed markets; remaining across emerging & other markets) | Global (>80 sales countries; ~6,800 workforce; suppliers in ~60 countries) | European operations: Sweden, Finland, Ireland, Portugal, Norway (~8,000 employees) |
| **Sector Scope** | Industrial engineering, machining, mining & rock solutions | Mining and infrastructure equipment and services | Advanced stainless steels, alloys, industrial heating | Metals mining and primary smelting |
| **Report Title** | *Sandvik Annual Report 2025* | *Epiroc Annual and Sustainability Report 2025* | *Alleima Annual Report 2025* | *Boliden Annual and Sustainability Report 2025* |
| **Reporting Year** | FY2025 (`2025-01-01` to `2025-12-31`, except Sandvik energy 1-month offset) | FY2025 (`2025-01-01` to `2025-12-31`) | FY2025 (`2025-01-01` to `2025-12-31`) | FY2025 (`2025-01-01` to `2025-12-31`) |
| **Publication Date (Manifest)** | `2026-03-12` | `2026-03-18` | `2026-03-23` | `2026-03-19` |
| **Official Source URL** | [`entire-en-svk-ar25.pdf`](https://www.annualreport.sandvik/en/2025/_assets/downloads/entire-en-svk-ar25.pdf) | [`annual-and-sustainability-report-2025.pdf`](https://reports.epirocgroup.com/media/ld4los1m/annual-and-sustainability-report-2025.pdf) | [`alleima-annual-report-2025.pdf`](https://www.alleima.com/siteassets/documents/ir/2025-ar/alleima-annual-report-2025.pdf) | [`Boliden_AR_2025_ENG_Print.pdf`](https://investors.boliden.com/sites/boliden-ir/files/pr/Boliden_AR_2025_ENG_Print.pdf) |
| **Local Filename** | `sandvik_annual_report_2025.pdf` | `epiroc_annual_and_sustainability_report_2025.pdf` | `alleima_annual_report_2025.pdf` | `boliden_annual_and_sustainability_report_2025.pdf` |
| **PDF Page Count** | `180` | `241` | `144` | `196` |
| **File Size** | `17,141,297` bytes (`17.14 MB` / `16.35 MiB`) | `6,868,483` bytes (`6.87 MB` / `6.55 MiB`) | `6,969,237` bytes (`6.97 MB` / `6.65 MiB`) | `12,845,907` bytes (`12.85 MB` / `12.25 MiB`) |
| **PDF SHA-256 (Retrospective)** | `b3f7b20c4dc8a59fd92bc6a89ed5b8efa19a0328b816837cae7d8864438af165` | `0f6ac036c297f60a21cb21e6a37defaa480e4e9c5977582d714bb9ace5a6842c` | `f9b2f1bc89e33dbe2025ffe971472c9ed4feb3761bfff7c799b2299ab61b3636` | `fa832f41fe6b15efeefd78dee477471bee4099e5e9a45d29bc324bdb31611710` |
| **PDF Format & Metadata** | PDF 1.7; created `2026-03-06`; RC4 128-bit metadata flag (text extraction permitted) | PDF 1.4 (`IronPdf` / `PDFium`); created `2026-03-18` | PDF 1.6 (`pdftk-java` / `itext`); created `2026-03-02`, modified `2026-03-09` | PDF 1.7 (`pdftk-java` / `itext`); created `2026-03-02`, modified `2026-03-05` |
| **Reporting Frameworks** | CSRD / ESRS, GHG Protocol, SBTi | CSRD / ESRS, GHG Protocol, SBTi | CSRD / ESRS, GHG Protocol, SBTi | CSRD / ESRS, GHG Protocol, SBTi, ICMM |
| **Document-Version Notes** | Statutory sustainability statement on printed pp. `51–111` (PDF indices `51–110`). | Statutory sustainability report on printed pp. `79–158`. | Statutory sustainability statement on printed pp. `95–131`; states English text is a translation of the Swedish original (which prevails in discrepancies, idx `134`). | Statutory sustainability statement on printed pp. `50–119`; states Swedish original prevails over English translation (idx `122`, `195`). |
| **External Assurance Scope** | **Limited assurance** under FAR RevR 19 by **Öhrlings PricewaterhouseCoopers AB** (report submitted `2026-03-09`, idx `111`, `170`). Excludes comparative figures and pages `1–50`, `114–171` (including executive summary KPIs). | **Limited assurance** under FAR RevR 19 by **Ernst & Young AB** (issued `2026-03-18`, idx `227`, `233–234`). Covers statutory sustainability report (pp. `79–158`). | **Limited assurance** under FAR RevR 19 by **Öhrlings PricewaterhouseCoopers AB** (signed `2026-03-19`, idx `133–134`). Covers pp. `95–131`; excludes comparative figures and pages outside the statement (e.g. p. `13` TRIFR summary). | **Limited assurance** under FAR RevR 19 by **Öhrlings PricewaterhouseCoopers AB** (signed `2026-03-04`, idx `121–122`). Covers pp. `50–119`; explicitly notes prior-year sustainability statement was not subject to limited assurance and excludes p. `12` strategic LTIF summary. |

---

## 3. Access, Copyright, and Licensing Boundaries

1. **Public Access & Storage:** All four PDFs are publicly accessible via corporate investor-relations URLs without paywalls or authentication. The automated download helper ([download_reports.py](../scripts/download_reports.py)) fetches them locally into `data/raw_reports/`.
2. **Third-Party Copyright:** The repository's [MIT License](../LICENSE) applies strictly to the benchmark code, configuration, diagnostic scripts, and original documentation authored by Mohana Kamineni. **Third-party corporate PDFs remain the intellectual property of their respective publishers** (Sandvik AB, Epiroc AB, Alleima AB, Boliden AB) and are excluded from version control via [`.gitignore`](../.gitignore) (`data/raw_reports/*.pdf`).
3. **Manifest Coverage Note:** As documented in [benchmark_manifest.json](../data/benchmark_manifest.json), cryptographic freezing covers the four structured JSON/JSONL specification files (`gold_annotations.json`, `gold_annotations.jsonl`, `source_manifest.json`, `benchmark_config.json`), not the binary PDFs. Recording the PDF SHA-256 hashes above retrospectively establishes exact local document identity for independent verification.
