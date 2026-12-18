# US molecular test-volume TAM models: transplant rejection and HPV ctDNA

Two open, sourced models of the **US market for blood tests in two areas where CareDx (NASDAQ: CDNA) sells**, forecast for 2025–2030:

1. **Transplant rejection testing.** Donor-derived cell-free DNA and gene-expression tests for kidney, heart and lung recipients.
2. **HPV ctDNA surveillance.** Blood tests that watch for recurrence of HPV-driven oropharyngeal and anal cancer. NavDx is the main example; it is now CareDx's, through the Naveris acquisition.

The models give **volumes only, with no dollars**. The unit is one billable test, meaning one blood draw. Each model is a cohort model: patients flow in each year from the registries, survive on published curves, and are tested on the schedule Medicare's MolDX coverage rules allow. The result is a **clinical ceiling**, the number of tests if every eligible patient were tested on the covered schedule. It is not a forecast of tests that will actually be run.

Every input carries a source ID with a URL. The model inputs are stored as JSON, a Python engine computes the results, and a builder writes an Excel workbook with live formulas. A LibreOffice recalculation confirms that the workbook matches the engine.

## Results (Base case and scenarios, tests per year)

**Transplant (kidney + heart + lung)**

| Scenario | 2025 | 2030E |
|---|---:|---:|
| Base | 691,874 | 763,273 |
| Bull | 691,874 | 1,076,709 |
| Bear | 691,874 | 440,464 |
| Supply up only | 691,874 | 811,479 |
| Supply down only | 691,874 | 700,181 |
| Coverage expansion only | 691,874 | 946,805 |
| Coverage contraction only | 691,874 | 561,472 |

- **Split by organ in Base 2025:** kidney 524,675, heart 105,429 and lung 61,769.
- **Surveillance and for-cause:** surveillance makes up 556,306 tests and for-cause (suspected rejection) 135,568.
- **Payable line:** the share of the ceiling whose insurer covers the test is 428,222 in 2025 and 473,157 in 2030.

**HPV ctDNA (oropharyngeal + anal)**

| Scenario | 2025 | 2030E |
|---|---:|---:|
| Base | 285,017 | 314,446 |
| Bull | 299,972 | 433,251 |
| Bear | 285,017 | 244,651 |
| Incidence up only | 299,972 | 336,196 |
| Incidence down only | 285,017 | 308,058 |
| Coverage expansion only | 285,017 | 408,236 |
| Coverage contraction only | 285,017 | 250,396 |

- **Split by cancer in Base 2025:** oropharyngeal 197,564 and anal 87,452. Gynecologic cancers enter only in the coverage-expansion cases, from 2029.
- **Observed volume:** NavDx ran about 42,000 tests in 2025, roughly 15% of the ceiling.

The full method, every input with its source, the judgement assumptions, market share and what would change the answer are in:

- [`docs/transplant_tam.md`](docs/transplant_tam.md)
- [`docs/oncology_tam.md`](docs/oncology_tam.md)

## Repository layout

| Path | What it holds |
|---|---|
| `transplant/make_tam_inputs.py` | Writes `tam_inputs.json`: every input with its source ID |
| `transplant/tam_engine.py` | Cohort engine; prints every scenario |
| `transplant/build_tam_workbook.py` | Writes the Excel workbook (13 sheets, live formulas) and checks it against the engine |
| `transplant/data/` | Values digitized from SRTR charts that are published only as images (Figs OV 5, OV 6, KI 39) |
| `oncology/make_onc_inputs.py`, `onc_engine.py`, `build_onc_workbook.py` | Same structure for HPV ctDNA (11 sheets) |
| `oncology/onc_market.json` | Market-share and observed-volume evidence |
| `workbooks/` | The two built workbooks |
| `docs/` | Method and source write-ups |

## Running it

You need Python 3.10+ and `openpyxl`. LibreOffice (`soffice`) is also needed for the workbook recalculation check.

```bash
pip install -r requirements.txt

cd transplant
python make_tam_inputs.py      # rebuild inputs from sources + digitized data
python tam_engine.py           # print the scenarios
python build_tam_workbook.py   # write workbooks/…Transplant….xlsx and verify

cd ../oncology
python make_onc_inputs.py
python onc_engine.py
python build_onc_workbook.py
```

The builder ends by recalculating the workbook in LibreOffice and comparing every scenario cell to the engine. The last run gave a maximum relative difference of 4e-15 for transplant and 2e-15 for oncology, with no error cells.

## Main sources

- **Transplants, survival and rejection:** the SRTR/OPTN Annual Data Reports for 2023 and 2024, the UNOS 2025 release, and USRDS 2025 chapter 7.
- **Coverage and test frequency:** the CMS MolDX LCDs and billing articles: L40060/L40058 and A60152/A60463 for transplant, A58376 for NavDx.
- **Cancer incidence:** CDC USCS and MMWR, plus peer-reviewed projections (PubMed IDs in the inputs).
- **Survival trials:** RTOG 1016, NRG-HN002, RTOG 98-11 and ACT II.
- **CareDx's own figures:** its 10-K and 10-Q filings, its earnings presentations, Investor Day 2024, and the Naveris 8-K/A exhibits.
- **Clinical literature:** ProActive registry, Poggio et al. (AJT 2021), Hanna 2023 and Rettig 2025.
- **Medicare claims:** data.cms.gov claims for lab code 0356U.

Local copies of these documents were kept while the models were built. They are not redistributed here; use the URLs in the inputs JSON.

## Caveats

- These are ceilings at the frequency Medicare covers. The gap between the ceiling and the tests actually run is penetration, and it is deliberately not modelled.
- Some inputs are judgement and are labelled as such: the cadence after year 3, the for-cause rates, the payable shares and the coverage-scenario timing. Each judgement input is varied in at least one scenario.
- AI tools assisted the research and the code. Each cited claim was checked against its source in a separate pass. Where a check changed something, the docs say so.
- As of December 2026. **This is not investment advice.**

## License

The code is under the MIT License; see `LICENSE`. Source data, figures and quoted text belong to their publishers.
