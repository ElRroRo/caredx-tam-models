# US Transplant Rejection-Testing TAM: Test Volumes 2025–2030E

**As of:** December 18, 2026 (revised; first version December 17) | **Workbook:** `workbooks/CDNA_Transplant_Testing_TAM_2025-2030.xlsx` (live formulas) | **Engine:** `transplant/tam_engine.py`, inputs `transplant/tam_inputs.json` | **Volumes only, no dollars.** | **Verified:** the first version's 17 source claims were checked against their sources (12 supported, 5 partly, 0 contradicted). The inputs added in this revision come from a separate assumption review whose claims were checked the same way.

**Revision of 2026-12-18.** The model now carries the five fixes recommended by a source-checked assumption review: for-cause testing recalibrated and extended to old kidney grafts, kidney and lung surveillance cut to 1 a year in years 4–5, heart-lung transplants counted once, lower kidney 10-year survival, and a payable line. §7 shows what each fix did.

**Unit:** one billable molecular allograft-rejection test, meaning one unit of service per blood draw. A paired dd-cfDNA + GEP draw (HeartCare) counts once, because the billing article bills one service per encounter.

**Scope:**
- Kidney, heart and lung.
- All US recipients and all payers, tested at the frequency Medicare's final MolDX LCD allows.
- Graft ages 0–10 years, plus for-cause testing in kidney grafts older than 10 years.
- **Excluded:** liver (no LCD surveillance limit found), surveillance in grafts older than 5 years (no test qualifies), for-cause testing in heart and lung grafts older than 10 years, and pre-transplant testing. Oncology (NavDx) has its own model in `docs/oncology_tam.md`.

**What the number means:** the clinical ceiling is the test count if every eligible recipient were tested on the covered schedule. It is a ceiling, not a forecast of tests actually run. The payable line (§2e) scales it down to the share of patients whose insurer covers the test.

This model replaces the market-volume section of an earlier, unpublished sample model. That sample cited no locations for its inputs, and several did not hold up (see §6).

---

## 1. Method

$$\text{Tests}_t=\sum_{s}\sum_{k=0}^{9} N_s(t-k)\times S_s(k+0.5)\times F^{cal}_{o(s)}(k)\;+\;P^{old}\times r^{old}$$

- **$N_s$: transplants per year.**
  - Segments are kidney deceased-donor, kidney living-donor, heart and lung.
  - The series covers all ages on the OPTN/SRTR basis, 2013–2025, and is then projected by scenario.
  - Lung flows are multiplied by (1 − 58/3,404), so the heart-lung transplants that SRTR puts in both totals are counted once, under heart.
- **$S_s$: survival at calendar mid-year.**
  - Log-linear between the sourced anchors.
  - Kidney now has a 10-year anchor.
  - Heart and lung continue the hazard of the last segment past 5 years.
- **$F^{cal}$: tests in calendar year $k$ after the transplant year.** Derived from the per-post-transplant-year cadence:
  - 60% of year-1 tests fall in the transplant's own calendar year, because year-1 schedules are front-loaded;
  - later years split 50/50 across two calendar years.
- **Two streams, summed:** scheduled surveillance and for-cause testing (suspected rejection).
- **$P^{old}\times r^{old}$: for-cause testing in kidney grafts older than 10 years.**
  - $P^{old}$ = 90,427: the USRDS count of people living with a kidney transplant (273,041) minus the model's own 2023 stock at graft ages 0–9 (182,614). It is held flat.
  - $r^{old}$ = 0.075 tests a year.
- **Scenario timing:** coverage scenarios start in **2027**, the first full year after the final LCD took effect on 2026-08-30. Transplant-flow scenarios start in 2026.

---

## 2. Results

### 2a. Clinical ceiling by scenario

| Scenario | 2025 | 2026E | 2027E | 2028E | 2029E | 2030E | CAGR 25–30 | 2030 vs Base |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Base** | **691,874** | **708,748** | **722,471** | **735,880** | **749,228** | **763,273** | **+2.0%** | — |
| **Bull** | 691,874 | 712,254 | 973,252 | 1,005,710 | 1,039,383 | 1,076,709 | +9.2% | +41.1% |
| **Bear** | 691,874 | 703,948 | 447,551 | 445,561 | 442,993 | 440,464 | −8.6% | −42.3% |
| Supply up only | 691,874 | 712,254 | 733,306 | 757,169 | 783,243 | 811,479 | +3.2% | +6.3% |
| Supply down only | 691,874 | 703,948 | 707,726 | 707,141 | 703,922 | 700,181 | +0.2% | −8.3% |
| Coverage expansion only | 691,874 | 708,748 | 890,133 | 909,459 | 927,380 | 946,805 | +6.5% | +24.0% |
| Coverage contraction only | 691,874 | 708,748 | 530,933 | 540,679 | 550,887 | 561,472 | −4.1% | −26.4% |

**Scenario definitions:**
- **Bull:**
  - Transplants return to their 2019–24 CAGR (kidney 3.3%, heart 5.2%, lung 4.3%), driven by IOTA, the OPO rule and DCD/NRP growth.
  - A test earns surveillance coverage past year 5: 1 test a year in years 6–10, with years 4–5 at 2 a year for every organ.
  - Kidney year 1 rises to 7 tests (the ARTS protocol).
  - For-cause testing is ×1.5.
- **Bear:**
  - The 2025 decline in deceased donors persists: kidney −1% a year, heart and lung flat.
  - MolDX reverts to the draft LCD: 2 tests a year after year 1 and none after year 3.
  - For-cause testing is ×0.5.
- **The four single-lever rows** change one lever at a time against Base. "Coverage" moves the surveillance schedule only; for-cause testing is not changed.

### 2b. Base case by organ

| Organ | 2025 | 2026E | 2027E | 2028E | 2029E | 2030E | CAGR | Share 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Kidney | 524,675 | 535,077 | 543,272 | 551,819 | 560,571 | 569,917 | +1.7% | 74.7% |
| Heart | 105,429 | 109,203 | 112,650 | 115,805 | 118,835 | 122,000 | +3.0% | 16.0% |
| Lung | 61,769 | 64,469 | 66,549 | 68,256 | 69,822 | 71,357 | +2.9% | 9.3% |
| **Total** | **691,874** | **708,748** | **722,471** | **735,880** | **749,228** | **763,273** | **+2.0%** | 100% |

| Base, 2025 | Surveillance | For-cause | For-cause share |
|---|---:|---:|---:|
| Kidney | 400,350 | 124,326 | 23.7% |
| Heart | 96,986 | 8,443 | 8.0% |
| Lung | 58,970 | 2,799 | 4.5% |
| **Total** | **556,306** | **135,568** | **19.6%** |

Kidney for-cause includes 6,782 tests a year in grafts older than 10 years.

### 2c. What drives it

| Base drivers | 2025 | 2026E | 2027E | 2028E | 2029E | 2030E |
|---|---:|---:|---:|---:|---:|---:|
| Kidney transplants | 28,387 | 28,855 | 29,331 | 29,815 | 30,307 | 30,807 |
| Heart transplants (incl. heart-lung) | 4,756* | 4,879 | 5,006 | 5,135 | 5,268 | 5,405 |
| Lung transplants (excl. heart-lung) | 3,418* | 3,491 | 3,565 | 3,642 | 3,720 | 3,799 |
| Kidney recipients, graft age 0–4 | 121,704 | 124,553 | 127,165 | 128,725 | 130,423 | 132,575 |

\*The 2025 heart and lung counts were not in any source the model read. They are 2024 × (1 + base growth) in every scenario. The assumption research gives 4,648 heart and 3,551 lung for 2025 including heart-lung, from a UNOS figure that was not opened. The model's heart figure is 2.3% above that, and its lung figure (on the same all-in basis, 3,418 + 58 = 3,476) is 2.1% below.

**Takeaways:**
- **Coverage moves the market far more than transplant supply.**
  - Supply cases move 2030 by −8% to +6%.
  - Coverage cases move it by −26% to +24%.
  - The 2–3% transplant growth "barely moves" the outcome; MolDX is the real lever.
- **Base growth is about +2.0% a year,** close to the transplant growth itself. Every source of growth above that has to come from penetration (more eligible tests actually run) or from coverage expansion.
- **For-cause is now a fifth of the market,** up from 3% in the first version. It is the part of the TAM that the LCD caps do not limit and that coverage scenarios do not touch.

### 2d. Cross-checks

- **CareDx's share of the TAM.**
  - CareDx's FY2025 10-K reports "approximately 200,000 commercial tests" in 2025. That is **28.9%** of the Base 2025 ceiling, on CareDx alone.
  - Natera (Prospera) and Eurofins (TRAC) do not disclose volumes, so the share of the TAM actually used cannot be observed.
  - Against the payable line (§2e), CareDx's share is 46.7%.
- **Actual usage against protocol.**
  - In CareDx's 2024 Investor Day data, patients get **7 / 24 / 10** tests in their first 3 years (kidney / heart / lung), against protocols of **15 / 38 / 20**.
  - That is roughly 47–63% adherence among patients already being tested.
  - The heart figures appear to count AlloMap and AlloSure as separate tests.
  - The kidney for-cause rate in this revision is built from the 7 (see A3).
- **Kidney stock.**
  - USRDS reports 273,041 people living with a functioning kidney transplant. It dates that count to 2024 in its highlights and to 2023 in its key-point box; the model treats it as end-2023.
  - On the same 2023 basis, the model holds 182,614 kidney recipients inside the 10-year window, which is 66.9% of the USRDS count. The rest, 90,427, now enter the model through for-cause testing only.
  - By 2025 the window holds 197,977. That figure is not comparable with the 2023 count, because the older stock is held flat rather than rolled forward.

### 2e. Payable view (new)

Clinical ceiling × Medicare + commercial covered lives, by organ (A12): kidney 60%, heart 90%, lung 30%.

| Scenario | 2025 | 2026E | 2027E | 2028E | 2029E | 2030E | Payable / ceiling 2030 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Base** | **428,222** | **438,669** | **447,313** | **455,793** | **464,240** | **473,157** | 62.0% |
| Bull | 428,222 | 440,885 | 599,972 | 620,310 | 641,503 | 664,983 | 61.8% |
| Bear | 428,222 | 435,677 | 276,069 | 274,917 | 273,399 | 271,900 | 61.7% |
| Supply up only | 428,222 | 440,885 | 454,159 | 469,231 | 485,726 | 503,657 | 62.1% |
| Supply down only | 428,222 | 435,677 | 438,131 | 437,919 | 436,060 | 433,876 | 62.0% |
| Coverage expansion only | 428,222 | 438,669 | 548,828 | 560,919 | 572,207 | 584,416 | 61.7% |
| Coverage contraction only | 428,222 | 438,669 | 327,326 | 333,490 | 339,941 | 346,623 | 61.7% |

**How to read it:**
- The shares are **CareDx's own coverage** (Investor Day 2024, slide 30), used as a proxy for the whole category.
  - A competitor with broader commercial contracts widens the payable market.
  - CareDx coverage gained since 2024 also widens it.
- Heart uses AlloMap's 90%, because a heart draw is billable if either test is covered. With AlloSure Heart's 40% instead, the Base 2025 payable figure falls by about 53,000.
- The line ignores ESRD-only Medicare ending 36 months after a kidney transplant. That is a further cut for kidney recipients who lose Medicare and have no other cover, and it is not sized here.
- It is a judgement line, not a sourced count. Use it as the denominator for a share-of-paid-tests view; use the ceiling for market size.

---

## 3. Inputs and sources

| Input | Value used | Source |
|---|---|---|
| Kidney transplants (incl. SPK), all ages | 2013 17,658 → 2023 28,142 → 2024 28,492 (text); other years read from the chart | S1: SRTR 2024 ADR Overview, Fig OV 5 + text |
| Kidney 2025 | 28,387 = 28,492 × 27,573 / 27,675 | S1 × S7: UNOS 2026-01-28 release (27,573, "102 fewer than 2024") |
| Heart (incl. heart-lung) | 2013 2,554 → 2023 4,599 → 2024 4,636 | S1: Fig OV 6 + text |
| Lung (incl. heart-lung in SRTR) | 2013 1,947 → 2023 3,080 → 2024 3,404; model uses × (1 − 58/3,404) | S1: Fig OV 6 + text. S18: the SRTR 2024 Heart chapter's adult recipient table lists 58 heart-lung recipients in 2024, and the Lung chapter's 3,404 includes "multiorgan procedures" |
| Kidney living-donor share | 21.7–32.5% (2013–24, adult, chart read); 22.1% in 2023 (text 6,048/27,351); 23.6% in 2025 (6,521/27,573) | S2 Fig KI 39; SRTR 2023 ADR; S7 |
| Kidney graft survival, deceased donor | 1-yr 94% (2023); 5-yr 76.2% (2019 cohort, chart read); **10-yr 55.3%** | S6: USRDS 2025 ADR Fig 7.5a/7.5b; cross-check SRTR 2023 ADR: 5-yr DBD 77.4%, DCD 75.8%; S15: Poggio 2021, median 11.7 yrs |
| Kidney graft survival, living donor | 1-yr 98%; 5-yr 87.2% (2019 cohort, chart read); **10-yr 69.7%** | S6; S15: Poggio 2021, median 19.2 yrs |
| Heart survival (patient, as proxy) | 91.5 / 85.9 / 80.3% (1/3/5-yr; 5-yr is adults 2016–18, 1- and 3-yr labelled "overall") | S3: SRTR 2023 ADR Heart, Fig HR 50 |
| Lung survival (patient, as proxy) | 89.2 / 73.6 / 60.1% (1/3/5-yr, 2017–19) | S4: SRTR 2024 ADR Lung, Fig LU 49 |
| Surveillance caps | Year 1: kidney 6, heart 12, lung 12; years 2–3: 4/yr | S8: final LCD L40060 / L40058 |
| After year 3 | No numeric cap ("clinical validity and utility of the analyte"); no test yet qualifies past year 5. No for-cause frequency limit found in the LCD text | S8; S9: billing article A60152 |
| Draft LCD (bear basis) | "2 per year" after year 1 | S10: response to comments A60463 |
| LCD status | Published 2026-07-16, effective 2026-08-30; affirms kidney, heart, lung, for-cause + surveillance | S11: CDNA Q3'26 10-Q |
| Center protocols / actual usage | ARTS 7,4,4; HARTS 11,4,4; ALRTS 12,4,4; current 7/24/10 over 3 yrs | S12 / S16: CDNA Investor Day 2024, slide 22 |
| CareDx for-cause mix | "roughly 50%" of kidney volume (Q1 2026 call); "a little over 50%" (Q2 2026 call) | S16 |
| For-cause work-ups per rejection | 254 for-cause biopsies / 88 rejections = 2.9. The 88 is the sum of 26 ABMR + 62 TCMR; the paper does not state it. Its Table 1 gives 255 (60.1%) for-cause against 254 (59.9%) in the text | S17: ProActive (Bromberg, Transplantation 2024) |
| Acute rejection by 1 yr | Kidney 5.4–7.4%; heart 14.3–20.0%; lung 8.1–11.5% | S2 Fig KI 81; S5 Fig HR 68; S4 Fig LU 55 |
| People living with a kidney transplant | 273,041 | S6: USRDS |
| Covered lives (payable view) | AlloMap Heart ~90%, AlloSure Kidney ~60%, AlloSure Heart ~40%, AlloSure Lung ~30% | S19: CDNA Investor Day 2024, slide 30 |

**Chart reads:**
- Where SRTR publishes a series only as a chart (Fig OV 5, OV 6, KI 39), I located the marker centroids in the published image.
- Against the counts SRTR states in its text, the reads are within 0.3%: kidney 28,488 vs 28,492, heart 4,600 vs 4,599, lung 1,942 vs 1,947.
- Text values replace the chart reads wherever SRTR states them.
- USRDS 5-year survival was read from its chart against 10-point gridlines (±0.5 pt).

**Local copies:** SRTR chapters, UNOS release, USRDS chapter PDF and chart data were saved by the author and are not redistributed here; every source has a URL in the inputs JSON. The digitized chart values are in `transplant/data/`.

---

## 4. Assumptions (judgement, not sourced facts)

| ID | Assumption | Value | Varied in |
|---|---|---|---|
| A1 | Surveillance in years 4–5 (the LCD gives no number) | Heart 2/yr; kidney and lung **1/yr**. Heart has late-graft evidence (SHORE, median 48.8 months of follow-up); kidney and lung registries stop at 3 years or earlier | Contraction 0; expansion 2 + years 6–10 |
| A2 | Years 6–10 if a test meets the >5-yr criteria | 1/yr | Bull, coverage expansion |
| A3 | For-cause tests per surviving recipient (no LCD frequency limit) | **Kidney:** 1.75 / 0.875 / 0.875 in years 1–3, then 0.25/yr in years 4–10. This is CareDx's observed 7 tests per patient over 3 years × ~50% for-cause = 3.5, split 2:1:1. **Heart:** 0.491 in year 1, then 0.246. **Lung:** 0.289, then 0.145. Both are 2.9 work-ups per rejection × SRTR 1-yr rejection | Bull ×1.5, Bear ×0.5 |
| A4 | Year-1 tests in transplant calendar year | 60% | Timing only |
| A5 | Graft-age window; old kidney grafts | 10 years; plus **0.075 for-cause tests/yr** on 90,427 kidney grafts older than 10 years, held flat (research range: 0.05–0.10) | For-cause multiplier |
| A6 | Coverage scenarios start | 2027 | — |
| A7 | Contraction design | Draft LCD: 2/yr in years 2–3, none after year 3 | Bear, contraction |
| A8 | Growth cases | Base = ½ of 2019–24 CAGR; up = full CAGR; down = kidney −1%, heart/lung flat | Supply cases |
| A9 | Heart/lung survival | Patient survival as a proxy for graft survival (a slight overstatement) | Limitation |
| A10 | Kidney 10-yr survival | **DD 55.3%, LD 69.7%**: Poggio medians under a constant hazard (the first version implied 58.6% / 75.2%) | Limitation |
| A11 | Heart-lung transplants | Counted once, under heart | — |
| A12 | Payable shares | Kidney 60%, heart 90%, lung 30% of the ceiling (CareDx covered lives as a category proxy) | Shown beside every scenario |

**A note on A3.** The kidney for-cause rate comes from observed usage among patients already tested, while surveillance comes from the LCD cap. That mix is deliberate: for-cause has no cap, so observed use is the best available measure of the need. It probably still understates the need, because untested patients also have suspected-rejection episodes. Kidney for-cause in Base 2025 (124,326) is 23.7% of the kidney ceiling. CareDx alone reports "roughly 50%" for-cause in a kidney volume it does not split by organ, which is consistent with a large for-cause pool but does not size it.

---

## 5. What would change the answer

1. **MolDX after year 3.** Years 4–5 are now worth 8.8% of the Base 2030 ceiling, down from 16–17% once kidney and lung moved to 1 a year. Reverting to the draft LCD removes 26.4% of 2030 volume, which keeps it the single largest risk to the market's size.
2. **A test qualifying past year 5.** Coverage expansion adds 24.0% by 2030. It is the upside a long-term-surveillance study (CareDx or Natera) would unlock.
3. **The for-cause rate.** It is now 19.6% of the ceiling and rests on two CareDx statements plus one registry ratio. Each ±0.1 a year on kidney years 4–10 moves 2025 kidney for-cause by about 10,800 tests. That is the softest large input left.
4. **Transplant supply.** IOTA and the OPO rule are real but worth single-digit percentages by 2030.
5. **Unknown penetration.** CareDx alone is 29% of the ceiling and 47% of the payable line, and the competitors' volumes are undisclosed. The gap between the TAM and tests actually run is where any company forecast has to work; this model deliberately does not guess it.

---

## 6. Differences from the earlier sample model

| Item | Earlier sample | This model | Why |
|---|---|---|---|
| 2025 TAM | 702,627 | 691,874 | Calendar-year conversion of post-transplant caps; years 4–5 at 1/yr for kidney and lung; for-cause from CareDx's observed mix; 10-yr window plus old-kidney for-cause, vs 15 years |
| Heart "graft survival" 91.5/85.9/80.3% | labelled graft | these are **patient** survival (SRTR) | Mislabelled in the sample |
| 2022 kidney transplants | 25,498 | 26,300 (SRTR chart read) | Sample value off by ~800 |
| Lung bilateral-only limit (84%) | applied | not applied | No such limit found in L40060 / A60152 |
| Years 4–5 at 2/yr | presented as an LCD rule | an assumption (A1): heart 2, kidney and lung 1 | The LCD sets no number after year 3 |
| For-cause 0.35/yr, years 1–15 | applied to all organs | organ-specific (A3), kidney grafts at all ages | No source for 0.35 |

---

## 7. What the 2026-12-18 fixes did (Base)

Each row adds one fix to the row above.

| Step | 2025 | 2030E |
|---|---:|---:|
| First version (2026-12-17) | 622,070 | 689,574 |
| + for-cause recalibrated (A3) | 730,853 | 809,600 |
| + for-cause on kidney grafts older than 10 years (A5) | 737,479 | 816,226 |
| + kidney and lung years 4–5 at 1/yr (A1) | 693,421 | 765,127 |
| + kidney 10-yr survival lowered (A10) | 692,944 | 764,510 |
| + heart-lung counted once (A11) | **691,874** | **763,273** |

| Scenario, 2030E | First version | Revised | Change |
|---|---:|---:|---:|
| Base | 689,574 | 763,273 | +10.7% |
| Bull | 882,747 | 1,076,709 | +22.0% |
| Bear | 382,874 | 440,464 | +15.0% |
| Supply up only | 732,597 | 811,479 | +10.8% |
| Supply down only | 634,257 | 700,181 | +10.4% |
| Coverage expansion only | 825,007 | 946,805 | +14.8% |
| Coverage contraction only | 436,333 | 561,472 | +28.7% |

**What happened:**
- The for-cause recalibration added about 109,000 tests in 2025.
- Cutting kidney and lung years 4–5 took back about 44,000.
- Survival and the heart-lung fix are small: about −1,500 together in 2025 and −1,900 in 2030.
- The downside cases rose most. For-cause testing is outside the LCD caps, so a coverage reversal now removes a smaller share of the market: 26% instead of 37%.
