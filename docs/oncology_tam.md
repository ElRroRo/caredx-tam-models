# Oncology (NavDx) TAM: US HPV ctDNA Test Volumes 2025–2030E, Assumption Research and Market Share

**As of:** December 17, 2026 | **Workbook:** `workbooks/CDNA_HPV_ctDNA_Testing_TAM_2025-2030.xlsx` (live formulas, 11 sheets) | **Engine:** `oncology/onc_engine.py`, inputs `oncology/onc_inputs.json` (written by `make_onc_inputs.py`) | **Volumes only, no dollars.**

**How it was checked:**
- Two AI-assisted research passes did the reading: one on inputs, one on market share.
- Four independent checking passes opened the cited sources.
- On the inputs report, 115 claims were checked: 79 supported, 16 partly, 14 not in source, 4 uncited, 2 contradicted. Both contradicted items were coverage dates. The verbatim CMS text shows one pass read revision dates and the other read coverage dates (section 6).
- On the market-share report, 29 claims were checked: 17 supported, 7 partly, 5 not in source (all five are its competitor-volume guesses), 0 contradicted.
- The workbook was recalculated in LibreOffice and matches the engine to 2e-15.
- The figures written in this note got a fifth source check: 52 claims, 48 supported. Three rounding slips and one wrongly worded date explanation were corrected.

**Unit:** one NavDx-type blood test (one draw). **Scope:** US, all payers, adults with HPV-attributable cancers at the sites Medicare covers. **What the number means:** a *clinical ceiling* — every eligible patient tested on the full MolDX schedule. It is not a forecast of tests that will be run.

## Bottom line

- **Base ceiling:** ~285k tests in 2025, rising to ~314k in 2030 (+2.0% a year 2026–30).
  - HPV+ oropharyngeal cancer (OPC) is about 69% of it, anal SCC about 31%.
  - Growth comes only from more cases (older men's OPC, women's anal cancer). The coverage rules are already in place.
- **The scenarios spread mainly on coverage, not incidence.**
  - Incidence moves 2030 by only −2% to +7% (308k–336k).
  - Coverage expansion (an aid-to-diagnosis test from 2028, gynecologic cancers from 2029) lifts 2030 to ~408k.
  - A hypothetical trim of years 3–5 cuts it to ~250k.
  - Bull ~433k, Bear ~245k.
- **NavDx ran ~42k tests in 2025** (derived from audited revenue) **and ~60k in 2026E.**
  - That is ~15% of the 2025 ceiling and ~21% of 2026's (22% at the Q4 run-rate).
  - Most of the gap is real-world cadence. One study's patients averaged 2.6 tests over ~28 months, against 14 allowed over 5 years. Few patients go untested by a rival.
- **Market share:** NavDx is effectively the HPV-specific ctDNA market.
  - It was the only lab billing code 0356U to Medicare in 2023–24.
  - It is the only test MolDX covers for HPV+ OPC and anal surveillance.
  - No competitor discloses HPV volumes. A judgement estimate is ~85–95% of HPV-specific ctDNA tests.
  - The real competition is **non-use and under-use**, plus a future threat from tumor-informed MRD (Natera Signatera) and in-house academic assays.

## 1. Method

$$\text{Tests}_t = \sum_{i}\sum_{k=0}^{6} N_i(t-k)\cdot E_i\cdot \text{TPC}_i(k) \;+\; D_i\cdot N_i(t)$$

**Inputs:**
- $N_i$: new HPV-attributable cases in indication $i$.
  - Starting point: CDC 2018–2022 average, centred on 2020, split by sex.
  - Grown 2020–25 at the Base rates; from 2026 at each scenario's rates.
- $E_i$: share entering post-treatment surveillance (curative intent, no evidence of disease).
- $\text{TPC}_i(k)$: tests per eligible case in calendar year $k$ after diagnosis. It equals $\sum_j w(k,j)\,F_i(j)\,S_i(j-\tfrac12)$, where:
  - $F_i(j)$ is the MolDX schedule for post-treatment year $j$;
  - $S_i$ is the share alive and recurrence-free;
  - $w(k,j)$ spreads each post-treatment year over calendar years. It assumes diagnosis dates are spread evenly through the year, with a 0.25-year lag from diagnosis to the end of treatment.
- $D_i$: a diagnostic/baseline test per new case. It applies only in the expansion scenarios, because Medicare covers surveillance only today.

**Rules:**
- Before `policy_start_year` (2027), every scenario uses the Base schedule.
- Testing stops after post-treatment year 5, where the MolDX schedule ends.

## 2. Results

### 2a. Total addressable tests by scenario

| Scenario | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | CAGR 26–30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base** | 285,017 | 290,652 | 296,410 | 302,293 | 308,304 | 314,446 | 2.0% |
| Bull (incidence up + coverage expansion) | 299,972 | 306,032 | 312,760 | 349,640 | 424,465 | 433,251 | 9.1% |
| Bear (incidence down + coverage contraction) | 285,017 | 290,463 | 235,039 | 238,360 | 241,551 | 244,651 | −4.2% |
| Incidence up only | 299,972 | 306,032 | 312,760 | 320,108 | 327,930 | 336,196 | 2.4% |
| Incidence down only | 285,017 | 290,463 | 295,390 | 299,865 | 304,067 | 308,058 | 1.5% |
| Coverage expansion only | 285,017 | 290,652 | 296,410 | 329,926 | 402,091 | 408,236 | 8.9% |
| Coverage contraction only | 285,017 | 290,652 | 236,059 | 240,736 | 245,514 | 250,396 | −3.7% |

**"Incidence up" changes 2025 as well as later years.** It uses the SEER p16+ share of OPC (75.3%) instead of CDC's 70% attributable fraction, so it is a level choice, not only a growth choice.

### 2b. Base case by indication

| Indication | 2025 | 2030 | New cases 2025 → 2030 | Eligible for surveillance 2025 → 2030 |
|---|---:|---:|---:|---:|
| HPV+ oropharyngeal SCC | 197,564 | 215,872 | 17,476 → 19,101 | 16,602 → 18,146 |
| HPV+ anal SCC | 87,452 | 98,574 | 8,562 → 9,655 | 7,192 → 8,110 |
| Gynecologic (not covered) | 0 | 0 | 14,129 → (expansion only) | — |

**Tests per eligible case over the full 5 years** (after survival): OPC 12.4 of 14 allowed, anal 12.8 of 16.

**What is in the coverage-expansion line in 2030:**
- ~65k gynecologic surveillance tests.
- ~29k diagnostic/baseline tests (OPC 19.1k, anal 9.7k).

### 2c. Cross-checks against published projections

- **Men's OPC.** Base grows men's HPV-attributable OPC at 2.0% a year, which gives ~16.6k attributable, or ~23.0k HPV-associated, male OPC cases in 2030 (÷ 0.72, CDC's male attributable share). Damgacioglu projects a peak of 23,850 in the mid-2030s, so the two are consistent.
- **All OPC.** Tota projects 30,629 OPC cases of all types by 2029. Base implies ~26.8k HPV-associated (18,763 attributable ÷ 0.70), so Base sits below Tota. The Bull growth rates are closer to Tota.
- **Anal SCC.** Base uses Garg's implied growth (women 2.8%, men 1.5% a year). The levels differ from Garg's because CDC's count includes rectal SCC.

## 3. Inputs and sources

| Id | What it supplies | Source | Check |
|---|---|---|---|
| O1 | New cases: OPC 16,000 (M 13,600 / F 2,400), anal 7,600 (F 5,300 / M 2,300), cervix 11,100, vulva + vagina 3,700 | CDC HPV-attributable cancers, USCS 2018–2022 — cdc.gov/cancer/hpv/cases.html | Supported (every row) |
| O2 | Historical trends 1999–2015 (OPC +2.7% M / +0.8% F; anal +2.1% M / +2.9% F; cervix −1.6%) | Van Dyne, MMWR 2018 | Supported |
| O3 | Men's OPC peaks at 23,850/yr in the mid-2030s | Damgacioglu, Lancet Reg Health Am 2022 (PMID 34927126) | Supported |
| O4 | OPC 20,124 (2016) → 30,629 (2029) | Tota, JCO 2019 (PMID 31026209) | Supported |
| O5 | Anal SCC ~2,150 M / ~4,600 F (2016–20) → ~2,700 / ~7,000 (2031–35) | Garg/Damgacioglu, JNCI 2024 (PMID 38837335) | Supported |
| O6 | 75.3% of tested US OPC is p16+ | SEER 22 2018–21 (PMID 40250084) | Supported (computed 19,406 / 25,759) |
| O7 | 2.7% of HPV+ OPC metastatic at diagnosis; SEER stage splits for anus and cervix | PMID 41525711; SEER Stat Facts | Supported |
| O8 | Survival anchors: RTOG 1016 5-yr PFS 78.4%; NRG-HN002 2-yr PFS 90.5%; RTOG 98-11 anal 5-yr DFS 67.8%; ACT II 3-yr PFS 73–74% | PubMed abstracts | Supported (EMBRACE-I and LACC not checked) |
| O9 | Coverage: NavDx covered for recurrence in HPV-driven OPC and anal SCC; at most once a month; OPC effective for 6/26/2023; anal added "effective for 1/8/2025" in revision R15, published late 2025 | MolDX billing article A58376 (saved copy, not redistributed) | Supported; dates read verbatim |
| O10 | Schedule: OPC 4/4/2/2/2 (14 tests); anal 4/4/4/2/2 (16) | naveris.com/faq; CareDx Q1'26 deck p.16 | Supported |
| O11 | Consensus cadence: every 3 months in years 1–2, every 6 months in years 3–5 | California Head and Neck Consortium (PMID 41343754) | Partly: the cadence is quoted on a Naveris page, not in the abstract |
| O12 | Real-world use: mean 2.6 tests over 27.9 months (Hanna 2023); median 6 tests over 23 months (Rettig 2025) | PMIDs 37566241, 39715483 | Supported |
| O13 | NavDx Q3'26: 15,150 tests, \$12.5M, \$823 per test, +35% YoY; Q4 guide 15–17k tests; ADLT \$1,800 | CareDx Q3'26 10-Q and deck | Supported |
| O14 | Naveris FY25 revenue \$34,337k, 37% from Medicare; Q1'26 \$10,811k, 38% | 8-K/A EX-99-1 / EX-99-2 | Supported |
| O15 | Medicare FFS claims for 0356U (section 5b) | data.cms.gov | Re-checked independently |
| O16 | Pipeline: H&N aid-to-diagnosis "Clinically Validated"; gynecologic "Planned"; cervical sensitivity 39% in stage I/II vs 90% in stage III/IV | CareDx Q1'26 deck; PMID 42000375 | Supported |

## 4. Assumptions (judgement, not sourced facts)

| # | Assumption | Value | Evidence it leans on |
|---|---|---|---|
| J1 | Share of HPV+ OPC entering surveillance | 95% | 97.3% are non-metastatic (O7); allows for frail patients and refusals |
| J2 | Share of anal SCC entering surveillance | 84% | SEER: 14% distant, 8% unknown stage |
| J3 | Alive and recurrence-free at the end of years 1–5 | OPC 92/87/84/81/79%; anal 85/78/74/71/68% | Trial PFS/DFS (O8). Real-world recurrence is 15–25% for OPC (Berger) |
| J4 | Men's OPC growth from 2026 | 2.0% base (1.2% down / 2.7% up) | O2's historical 2.7% vs O3's slowing to a mid-2030s peak (~1.6% implied) |
| J5 | Lag from diagnosis to end of treatment | 0.25 yr | Work-up plus ~7 weeks of chemoradiation. Coverage starts 1 day after surgery or 7 days after chemo-radiation (O14) |
| J6 | Gynecologic coverage (expansion only) | From 2029, 40% of cases, OPC schedule | Low early-stage sensitivity (39%) suggests coverage limited to locally advanced disease (O16) |
| J7 | Diagnostic/baseline test (expansion only) | 1 per new case from 2028 | Aid-to-diagnosis is "Clinically Validated" (O16). Consensus supports a baseline test (O11). No coverage pathway yet |
| J8 | Contraction | Years 3–5 at 1 test a year from 2027 | Hypothetical. No proposed MolDX change was found |

**Left out, so the ceiling is conservative on these:**
- Confirmatory retests after a positive result (the consensus recommends retesting at 1 month).
- Testing after salvage treatment.
- Non-oropharyngeal HPV+ head and neck cancer.
- Neck-mass work-ups in patients who turn out not to have cancer. These are part of management's aid-to-diagnosis TAM, but there is no sourced count.

## 5. Market share and observed volumes

### 5a. NavDx volume history

| Period | Tests | Revenue | Revenue per test | How |
|---|---:|---:|---:|---|
| Q3 2025 | ~11,222 | \$9.10M | ~\$811 | 15,150 / 1.35. Revenue from the 10-Q pro forma (\$109,151k − \$100,055k) |
| FY2025 | ~42,000 (41.3k–44.2k) | \$34.34M audited | ~\$811 (\$770–\$823) | Patient-testing revenue \$34,021k ÷ Q3'25's implied \$811. The range uses the \$770–\$823 per-test figures seen in 2026 (Q2'26 call guidance assumption \$770; Q3'26 actual \$823) |
| Q1 2026 | n/d | \$10.81M | n/d | 8-K/A EX-99-2 |
| Q2 2026 | n/d | \$11.87M | n/d | 9M'26 pro forma \$411,688k − reported \$389,010k, minus Q1 |
| Q3 2026 | 15,150 | \$12.5M | \$823 | Reported |
| Q4 2026 guide | 15,000–17,000 | ~\$13.2M | ~\$825 | Reported guide |
| FY2026E | ~59,700 (57.7k–61.6k) | ~\$48.4M | — | 1H revenue / \$770–\$823, plus Q3, plus the Q4 guide |

**Cumulative milestones:**
- More than 100,000 tests for more than 40,000 patients by 2025-11-17 (Naveris).
- More than 130,000 tests by 2026-07-07 (CareDx 8-K).
- About 2,000 active ordering physicians.

**Management outlook:** NavDx is to grow "30%-40% for the next two years, so through 2027", with "price appreciation up to \$1,000 or higher over time" (Q3'26 call). On 1 October 2026 NavDx moved onto CareDx's billing platform.

**Adoption:** in a 2024 survey, 75% of 73 head and neck surgeons (79% academic) said they use ctHPVDNA (Barlow et al., COSM 2025 poster).

### 5b. Medicare fee-for-service claims, code 0356U, every US biller

| Year | Services | Beneficiaries | Avg allowed | Billing labs |
|---|---:|---:|---:|---|
| 2023 | 700 | 684 | \$811 | Naveris (Durham NC) only |
| 2024 | 4,481 | 2,871 | \$1,545 | Naveris (Durham NC) only |

- Medicare FFS only, excluding Medicare Advantage. The CY2025 file is not out yet.
- The 2024 jump follows ADLT pricing at \$1,800 from 2024-04-01.
- About 1.6 tests per beneficiary in 2024, well below the 4 a year allowed in years 1–2.

### 5c. Share of the ceiling

| Year | NavDx tests | Base ceiling | Share of ceiling |
|---|---:|---:|---:|
| 2025 | ~42,000 | 285,017 | ~14.7% |
| 2026E | ~59,700 | 290,652 | ~20.5% |
| Q4'26 run-rate × 4 | ~64,000 | 290,652 | ~22.0% |

**The 2025 share is understated.** Anal coverage was published only late in 2025, so the anal part of the 2025 ceiling (87k) was hardly billable. On an OPC-only ceiling, NavDx's 2025 share is about 21%.

### 5d. Who else tests these patients

| Test | Covered by Medicare for HPV+ OPC / anal surveillance? | Note |
|---|---|---|
| **NavDx** (CareDx) | **Yes** | Only biller of 0356U in 2023–24 |
| Signatera (Natera) | No | Covered for other tumours and for ICI monitoring. Natera's Q3'26 deck lists head & neck as an "emerging indication". Natera ran 769k clinical MRD tests in 2025 (Signatera plus Latitude), with no head and neck split |
| RaDaR (NeoGenomics) | No | A58376 covers it for **HPV-negative** head and neck only |
| Mayo DHPVA (HPV-16) / DHPVR (5 types), UMich MyHPVscore (6 types) | No | In-house HPV ctDNA assays; volumes not disclosed |
| HPV-SEQ (Sysmex, 0470U) | No | No Medicare FFS claims in 2024 |
| Academic assays (MGH HPV-DeepSeek, MSK, DFCI) | No | Research and trial use |

**Share estimate (judgement):** NavDx has ~85–95% of HPV-specific ctDNA tests in the US.

The market-share research pass put NavDx at ~75% of all blood monitoring in these cancers, against Signatera ~12%, academic labs ~6% and others. Its competitor volumes rest on assumed percentages (for example, "0.5–1.5% of Signatera volume"), not data, so they are not used here.

**Trend:**
- NavDx volume grew ~35% YoY in Q3'26.
- No competitor has HPV-positive surveillance coverage.
- The risks are a future MolDX technical assessment for Signatera in HPV+ OPC (Natera is building head and neck evidence) and the yearly ADLT reset, which ties Medicare's \$1,800 to private-payer rates. Realized revenue per test is ~\$823.

## 6. Assumption research: what the checks changed

- **Coverage dates.** A revision date and a coverage date differ in this article.
  - Revision R15 is dated 12/18/2025, after Naveris's 2025-11-17 announcement. Its anal-SCC item reads: "added Z85.048 ... effective for 1/8/2025".
  - Revision R7 is dated 1/1/2024. Its NavDx item reads: "added Z85.810, Z85.818, and Z85.819 ... effective for 6/26/2023".
  - One pass read the revision dates, the other the coverage dates. Both are correct.
  - The model counts OPC from 2023 and anal SCC from 2025, but little 2025 anal testing could be billed before the late-2025 publication.
- **Cadence:** 14 tests (OPC) and 16 (anal) are confirmed on Naveris's coverage page and in CareDx's deck. The billing article itself sets only "not more than once in a month", with the schedule "set based on the validity established".
- **Not used because they were unsourced or wrong:**
  - ACT II 3-year OS 82–86% (not in the abstract).
  - Cervix −11% a year in ages 20–24 (the source says −9.5%).
  - 2025 ACS counts (from memory).
  - The "~\$3B H&N aid-to-diagnosis TAM": it covers all viral-mediated cancers and is a management estimate.
  - NCCN surveillance intervals as quoted. Hanna quotes NCCN as every 3–4 months in years 1–2 and every 6 months in years 3–5.
  - The FDA-status quote (not found on the cited pages).
- **Payer reach:**
  - Medicare paid 37% of Naveris's 2025 revenue.
  - UnitedHealthcare lists NavDx as unproven.
  - Highmark and Blue Shield of California cover it.
  - CareDx cites "100 Million Covered Lives", not qualified as commercial.
  - The payable market is well below the clinical ceiling.
- **NCCN** has not adopted ctHPVDNA as standard surveillance. A 2025 review says guideline adoption awaits prospective outcome trials. A California consortium consensus (33 experts) endorses it.

## 7. What would change the answer

1. **Medicare coverage of aid-to-diagnosis or a baseline test.** It adds up to ~29k tests a year at today's incidence, and more if neck-mass work-ups count.
2. **Gynecologic coverage (NavDx+Gyn).** It adds ~65k a year if limited to locally advanced disease, and ~150k if all stages.
3. **Signatera or another MRD test winning HPV+ OPC coverage.** The ceiling would not change, but share would.
4. **The CY2025 Medicare claims file (expected mid-2027).** It will give the first anal-cancer volumes and the 2025 Medicare FFS count.
5. **The ADLT price reset**, which affects dollars, not this volume model, and **NCCN adoption**, which is the main lever on real-world cadence.

## 8. Gaps

- NavDx test counts before Q3 2025 are not disclosed. FY2025 tests are derived from revenue.
- No competitor reports HPV-specific volumes.
- The survival curves are judgement anchored to trials. Real-world recurrence-free survival may be lower.
- Medicare Advantage claims are not public.
