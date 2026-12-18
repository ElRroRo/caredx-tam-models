"""Write tam_inputs.json: every model input with its source id.

Run once; tam_engine.py and build_tam_workbook.py read the JSON.
Digitized values come from data/digitized_*.json (pixel-centroid reads of
SRTR ADR figures; validated against SRTR text values, max error 0.3%).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent / "data"
dig = json.loads((SRC / "digitized_OV5_OV6.json").read_text())
ki39 = json.loads((SRC / "digitized_KI39.json").read_text())

SOURCES = {
    "S1": {"title": "OPTN/SRTR 2024 Annual Data Report, Overview chapter (text + Figure OV 5 kidney/liver counts, Figure OV 6 heart/lung counts, 2013-2024; counts include retransplant and multiorgan; kidney includes SPK; heart and lung each include heart-lung)",
           "url": "https://srtr.hrsa.gov/adr/2024/Overview/", "local": "srtr/adr2024_Overview.html (+ img/OV_5.png, img/OV_6.png)"},
    "S2": {"title": "OPTN/SRTR 2024 ADR Kidney chapter: Figure KI 39 adult kidney transplants by donor type; Figure KI 81 acute rejection by 1 year (5.4%-7.4% by age, 2023)",
           "url": "https://srtr.hrsa.gov/adr/2024/Kidney/", "local": "srtr/adr2024_Kidney.html (+ img/Kidney_sel3.png)"},
    "S3": {"title": "OPTN/SRTR 2023 ADR Heart chapter (AJT 2025): 'Among adult patients who underwent transplant in 2016-2018, the 5-year survival was 80.3%. Overall 1-year and 3-year patient survival were 91.5% and 85.9%' (Figure HR 50; the 1- and 3-year figures are labelled 'overall' with no cohort year)",
           "url": "https://srtr.hrsa.gov/adr/2023/Heart/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12414510/", "local": "srtr/adr2023_Heart.html"},
    "S4": {"title": "OPTN/SRTR 2024 ADR Lung chapter: 'For those who underwent transplant in 2017-2019, the 1-year patient survival was 89.2%, 3-year patient survival was 73.6%, and 5-year patient survival was 60.1%' (Figure LU 49); acute rejection by 1 year 8.1%-11.5% (2023, Figure LU 55)",
           "url": "https://srtr.hrsa.gov/adr/2024/Lung/", "local": "srtr/adr2024_Lung.txt"},
    "S5": {"title": "OPTN/SRTR 2024 ADR Heart chapter: acute rejection by 1 year 14.3%-20.0% by adult age group (Figure HR 68); adult 5-year mortality 'around 20%' 2013-2023 (Figure HR 56)",
           "url": "https://srtr.hrsa.gov/adr/2024/Heart/", "local": "srtr/adr2024_Heart.txt"},
    "S6": {"title": "USRDS 2025 Annual Data Report, ESRD Vol., Ch. 7 Kidney Transplant: 273,041 people living with a functioning kidney transplant (Figure 7.4; highlights say 2024, key point says 2023); adjusted 1-year graft survival ~98% living donor / ~94% deceased donor in 2023 (Figure 7.5a); adjusted 5-year graft survival 2003-2019 (Figure 7.5b, 2019 values read from chart: LD 87.2%, DD 76.2%)",
           "url": "https://usrds-adr.niddk.nih.gov/2025/end-stage-renal-disease/7-kidney-transplant (PDF: https://usrds-adr-api.niddk.nih.gov/api/PDF?year=2025&chapterNumber=7&volumeNumber=2)",
           "local": "usrds/usrds2025_ch7_v2.pdf (+ fig75b-14.png)"},
    "S7": {"title": "UNOS press release 2026-01-28 'U.S. surpasses 49,000 organ transplants while deceased organ donations dip': 2025 kidney 27,573 (21,052 deceased, 6,521 living), 102 fewer than 2024; 16,550 deceased donors (-2.5%)",
           "url": "https://unos.org/media-resources/releases/u-s-surpasses-49000-organ-transplants-while-deceased-organ-donations-dip/",
           "local": "unos/unos_2025_release.html"},
    "S8": {"title": "CMS MCD: MolDX final LCD L40060 (Noridian) / L40058 (Palmetto) 'Molecular Testing for Solid Organ Allograft Rejection', effective 2026-08-30; surveillance caps in year 1 'Kidney (6), Heart (12), and Lung (12)'; 'a frequency of 4 per year in years 2 and 3'; later years 'according to the clinical validity and utility of the analyte'; no frequency limit for for-cause testing was found in the LCD text",
           "url": "https://www.cms.gov/medicare-coverage-database/view/lcd.aspx?lcdid=40060 ; ...lcdid=40058", "local": "(read online)"},
    "S9": {"title": "CMS MCD billing articles A60152 / A60146: 'To-date, NO test has met policy criteria for surveillance testing past 5 years post-transplantation'; 1 unit of service per molecular service per encounter",
           "url": "https://www.cms.gov/medicare-coverage-database/view/article.aspx?articleId=60152", "local": "(read via fetch tool)"},
    "S10": {"title": "CMS MCD response-to-comments article A60463: draft text 'After the first year, surveillance timepoints may continue at a decreased frequency of 2 per year'",
            "url": "https://www.cms.gov/medicare-coverage-database/view/article.aspx?articleId=60463", "local": "(read via fetch tool)"},
    "S11": {"title": "CareDx Q3 2026 Form 10-Q (filed 2026-10-29): final LCD L40060 / A60152 published 2026-07-16, effective 2026-08-30, affirms coverage in kidney, heart, lung for for-cause and surveillance",
            "url": "SEC EDGAR accession 0001217234-26-000061", "local": "filings/10-Q/2026-10-29_000121723426000061.pdf"},
    "S12": {"title": "CareDx Investor Day 2024 deck, slide 22 'Opportunity to improve patient adherence': protocol tests in first 3 years kidney 15 / heart 38 / lung 20 vs current 7 / 24 / 10; protocols Kidney ARTS 7,4,4; Heart HARTS 11,4,4; Lung ALRTS 12,4,4",
            "url": "CareDx investor relations", "local": "presentations/CDNA/2024-10_caredx-investor-day-2024.pdf"},
    "S13": {"title": "CareDx FY2025 Form 10-K, Item 1: 'During 2025, we performed approximately 200,000 commercial tests from our Brisbane, California laboratory.'",
            "url": "SEC EDGAR accession 0001217234-26-000018", "local": "filings/10-K/2026-02-25_000121723426000018.pdf"},
    "S14": {"title": "OPTN/SRTR 2023 ADR Kidney chapter: 'Five-year graft survival was only slightly lower for donation after circulatory death (DCD) transplants compared with donation after brain death transplants (75.8% versus 77.4%; Figure KI 58)'",
            "url": "https://srtr.hrsa.gov/adr/2023/Kidney/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12414513/", "local": "srtr/adr2023_Kidney.txt"},
    "S15": {"title": "Poggio et al., Am J Transplant 2021 (PMID 33346917), SRTR n=331,216: median kidney graft survival 11.7 years for deceased-donor and 19.2 years for living-donor transplants in the most recent era. Constant hazard implies 10-year survival 0.5^(10/11.7) = 55.3% (DD) and 0.5^(10/19.2) = 69.7% (LD)",
            "url": "https://pubmed.ncbi.nlm.nih.gov/33346917/", "local": "(abstract checked via Europe PMC)"},
    "S16": {"title": "CareDx Q1 2026 call: for-cause is 'roughly 50% of that volume' (kidney); Q2 2026 call: 'a little over 50% ... on for-cause on kidney'. CareDx Investor Day 2024 slide 22: current tests per patient in the first 3 years kidney 7 / heart 24 / lung 10 (CareDx internal data estimates)",
            "url": "CareDx earnings calls Q1/Q2 2026 (transcript summaries); investor relations", "local": "presentations/CDNA/2024-10_caredx-investor-day-2024.pdf (slide 22)"},
    "S17": {"title": "ProActive registry (Bromberg et al., Transplantation 2024, PMC11335081): of 424 biopsied kidney recipients, 254 (59.9%) had for-cause biopsies (Table 1: 255, 60.1%); 26 ABMR + 62 TCMR = 88 (20.8%, derived sum) showed rejection, i.e. ~2.9 for-cause work-ups per confirmed rejection",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11335081/", "local": "(full text checked on PMC)"},
    "S18": {"title": "OPTN/SRTR 2024 ADR: the Heart chapter's adult recipient table lists 58 heart-lung recipients in 2024 (heart total 4,636); the Lung chapter's 2024 total of 3,404 includes 'multiorgan procedures'",
            "url": "https://srtr.hrsa.gov/adr/2024/Heart/ ; https://srtr.hrsa.gov/adr/2024/Lung/", "local": "srtr/adr2024_Heart.txt, adr2024_Lung.txt"},
    "S19": {"title": "CareDx Investor Day 2024 slide 30: Medicare + commercial covered lives ~90% AlloMap Heart, ~60% AlloSure Kidney, ~40% AlloSure Heart, ~30% AlloSure Lung",
            "url": "CareDx investor relations", "local": "presentations/CDNA/2024-10_caredx-investor-day-2024.pdf (slide 30)"},
}

# ---- transplant flows (all ages) -------------------------------------------
TEXT_EXACT = {  # values stated in SRTR text override digitized reads
    "kidney": {2013: 17658, 2023: 28142, 2024: 28492},
    "heart": {2013: 2554, 2023: 4599, 2024: 4636},
    "lung": {2013: 1947, 2023: 3080, 2024: 3404},
}
flows, flow_src = {}, {}
for organ in ("kidney", "heart", "lung"):
    vals, srcs = {}, {}
    for y_s, v in dig[organ].items():
        y = int(y_s)
        if y in TEXT_EXACT[organ]:
            vals[y], srcs[y] = TEXT_EXACT[organ][y], "S1 text"
        else:
            vals[y], srcs[y] = int(round(v, -1)), "S1 figure, digitized (+/-25)"
    flows[organ], flow_src[organ] = vals, srcs
# 2025 kidney: SRTR-basis 2024 x UNOS 2025/2024 ratio (UNOS 2024 = 27,573 + 102)
flows["kidney"][2025] = round(28492 * 27573 / (27573 + 102))
flow_src["kidney"][2025] = "S1 2024 x S7 (27,573 / 27,675)"

# living-donor share of kidney transplants (adult, Figure KI 39 digitized); 2025 from UNOS
ld_share = {int(y): round(ki39["adult_LD"][y] / (ki39["adult_LD"][y] + ki39["adult_DD"][y]), 4)
            for y in ki39["adult_LD"]}
ld_share[2023] = round(6048 / 27351, 4)  # SRTR 2023 ADR kidney text (adult)
ld_share[2025] = round(6521 / 27573, 4)  # S7

def cagr(d, a, b):
    return (d[b] / d[a]) ** (1 / (b - a)) - 1

hist_cagr = {o: cagr(flows[o], 2019, 2024) for o in ("kidney", "heart", "lung")}

def path(g):
    return {str(y): g for y in range(2026, 2031)}

growth = {
    "base": {o: round(hist_cagr[o] / 2, 4) for o in hist_cagr},
    "up": {o: round(hist_cagr[o], 4) for o in hist_cagr},
    "down": {"kidney": -0.01, "heart": 0.0, "lung": 0.0},
}

# ---- cadence (tests per surviving recipient by post-transplant year 1..10) ----
CAD = {
    "lcd": {"kidney": [6, 4, 4, 1, 1, 0, 0, 0, 0, 0], "heart": [12, 4, 4, 2, 2, 0, 0, 0, 0, 0],
            "lung": [12, 4, 4, 1, 1, 0, 0, 0, 0, 0]},
    "expand": {"kidney": [7, 4, 4, 2, 2, 1, 1, 1, 1, 1], "heart": [12, 4, 4, 2, 2, 1, 1, 1, 1, 1],
               "lung": [12, 4, 4, 2, 2, 1, 1, 1, 1, 1]},
    "contract": {"kidney": [6, 2, 2, 0, 0, 0, 0, 0, 0, 0], "heart": [12, 2, 2, 0, 0, 0, 0, 0, 0, 0],
                 "lung": [12, 2, 2, 0, 0, 0, 0, 0, 0, 0]},
}
# For-cause tests per surviving recipient by post-transplant year 1..10 (Base, before the scenario multiplier).
# Kidney: calibrated to CareDx's observed mix (S16): ~7 tests per patient in the first 3 years, ~50% for-cause
#   -> 3.5 for-cause tests over years 1-3, split 2:1:1 (front-loaded like rejection); years 4-10 at 0.25/yr (A3).
# Heart / lung: SRTR 1-yr acute rejection (heart ~17% S5, lung ~10% S4) x 2.9 for-cause work-ups per confirmed
#   rejection (ProActive, S17); years 2-10 at half of year 1.
WORKUPS_PER_REJECTION = round(254 / 88, 2)
FOR_CAUSE = {
    "kidney": [1.75, 0.875, 0.875] + [0.25] * 7,
    "heart": [round(0.17 * WORKUPS_PER_REJECTION, 3)] + [round(0.17 * WORKUPS_PER_REJECTION / 2, 3)] * 9,
    "lung": [round(0.10 * WORKUPS_PER_REJECTION, 3)] + [round(0.10 * WORKUPS_PER_REJECTION / 2, 3)] * 9,
}
OLD_KIDNEY_FC_RATE = 0.075  # for-cause tests per kidney graft older than 10 years per year (A5)

def scen(label, flow_key, cad_key, fc_mult, desc):
    return {"label": label, "description": desc, "flow_case": flow_key, "cadence_case": cad_key,
            "flow_growth": {o: path(growth[flow_key][o]) for o in growth[flow_key]},
            "for_cause_multiplier": fc_mult,
            "cadence": {o: {"surveillance": CAD[cad_key][o],
                            "for_cause": [round(v * fc_mult, 4) for v in FOR_CAUSE[o]]}
                        for o in CAD[cad_key]}}

scenarios = {
    "Base": scen("Base", "base", "lcd", 1.0, "Final LCD caps as written; years 4-5 at 2/yr heart, 1/yr kidney and lung; for-cause calibrated to CareDx's observed kidney mix; transplants grow at half their 2019-24 CAGR."),
    "Bull": scen("Bull", "up", "expand", 1.5, "Transplants return to the 2019-24 CAGR (IOTA, OPO rule, DCD/NRP) AND a test earns surveillance past year 5 (1/yr in years 6-10), kidney year 1 at the 7-test ARTS protocol; for-cause x1.5."),
    "Bear": scen("Bear", "down", "contract", 0.5, "Donor decline persists (kidney -1%/yr, heart/lung flat) AND MolDX reverts to the draft 2/yr after year 1 with no surveillance after year 3; for-cause x0.5."),
    "Supply up only": scen("Supply up only", "up", "lcd", 1.0, "Base cadence; transplants at the full 2019-24 CAGR."),
    "Supply down only": scen("Supply down only", "down", "lcd", 1.0, "Base cadence; kidney -1%/yr, heart/lung flat."),
    "Coverage expansion only": scen("Coverage expansion only", "base", "expand", 1.0, "Base flows; surveillance 1/yr in years 6-10, kidney year 1 = 7."),
    "Coverage contraction only": scen("Coverage contraction only", "base", "contract", 1.0, "Base flows; draft-LCD 2/yr in years 2-3, none after year 3."),
}

inputs = {
    "as_of": "2026-12-17",
    "unit": "billable molecular allograft-rejection tests (1 unit of service per draw; a paired dd-cfDNA+GEP draw counts once)",
    "organs": ["kidney", "heart", "lung"],
    "sources": SOURCES,
    "flows": {o: {"values": {str(y): v for y, v in sorted(flows[o].items())},
                  "source": {str(y): s for y, s in sorted(flow_src[o].items())}} for o in flows},
    "flow_note": "Heart and lung 2025 not published in sources read; 2025 = 2024 x (1 + Base growth) in every scenario. Kidney 2025 bridged from UNOS.",
    "kidney_ld_share": {"values": {str(y): v for y, v in sorted(ld_share.items())},
                        "source": "S2 Figure KI 39 (adult, digitized); 2023 SRTR 2023 ADR text 6,048/27,351; 2025 S7 6,521/27,573"},
    "hist_cagr_2019_2024": hist_cagr,
    "survival": {
        "kidney_dd": {"anchors": {"1": 0.94, "5": 0.762, "10": 0.553}, "source": "S6 Fig 7.5a (1-yr, 2023) and Fig 7.5b (5-yr, 2019 cohort, chart read); cross-check S14 5-yr DBD 77.4% / DCD 75.8% (2023 ADR); 10-yr from S15 median 11.7 yrs", "kind": "graft"},
        "kidney_ld": {"anchors": {"1": 0.98, "5": 0.872, "10": 0.697}, "source": "S6 Fig 7.5a (1-yr, 2023) and Fig 7.5b (5-yr, 2019 cohort, chart read); 10-yr from S15 median 19.2 yrs", "kind": "graft"},
        "heart": {"anchors": {"1": 0.915, "3": 0.859, "5": 0.803}, "source": "S3 patient survival: 5-yr adults 2016-2018; 1- and 3-yr labelled overall (proxy for graft survival)", "kind": "patient (proxy)"},
        "lung": {"anchors": {"1": 0.892, "3": 0.736, "5": 0.601}, "source": "S4 adult patient survival, 2017-2019 cohort (proxy for graft survival)", "kind": "patient (proxy)"},
    },
    "survival_method": "Log-linear between anchors (0 -> 1.0); beyond the last anchor, the hazard of the last segment continues. Evaluated at calendar mid-year k+0.5.",
    "max_graft_age": 10,
    "policy_start_year": 2027,
    "policy_start_note": "Coverage (cadence/for-cause) scenarios apply from 2027, the first full year after final LCD L40060 took effect (2026-08-30). Years before use Base cadence. Flow scenarios apply from 2026.",
    "year1_calendar_share": 0.6,
    "year1_calendar_share_note": "Share of post-transplant-year-1 tests that fall in the calendar year of the transplant. Year-1 schedules are front-loaded (ARTS kidney 7 tests, HARTS 11, ALRTS 12 in year 1, S12); 0.6 is an assumption. Later years split 0.5/0.5.",
    "for_cause_note": "No for-cause frequency limit found in the LCD text (S8). Kidney calibrated to CareDx's observed mix (S16: ~7 tests per patient in years 1-3, ~50% for-cause) -> 1.75 / 0.875 / 0.875 in years 1-3, 0.25/yr in years 4-10, plus 0.075/yr on grafts older than 10 years. Heart and lung: 2.9 for-cause work-ups per confirmed rejection (S17) x SRTR 1-year acute rejection (heart ~17% S5, lung ~10% S4) in year 1, half that in years 2-10.",
    "workups_per_rejection": WORKUPS_PER_REJECTION,
    "old_kidney_for_cause_rate": OLD_KIDNEY_FC_RATE,
    "old_kidney_stock_note": "Kidney grafts older than 10 years = USRDS people living with a functioning kidney transplant (S6, 273,041, end-2023) minus the model's 2023 kidney stock at graft ages 0-9; held flat 2025-2030 (A5).",
    "heart_lung_overlap_2024": 58,
    "heart_lung_note": "SRTR heart and lung totals both include heart-lung transplants (58 in 2024, S18). They are kept in heart and removed from lung: lung flows x (1 - 58/3,404) in every year.",
    "payable_share": {"kidney": 0.60, "heart": 0.90, "lung": 0.30},
    "payable_note": "Payable line = clinical ceiling x Medicare+commercial covered lives (S19): kidney 60% (AlloSure Kidney), heart 90% (AlloMap; a heart draw is billable if either test is covered; AlloSure Heart alone is 40%), lung 30% (AlloSure Lung). CareDx's own coverage, used as a proxy for the category. Ignores ESRD-only Medicare ending 36 months after a kidney transplant.",
    "scenarios": scenarios,
    "check_values": {"caredx_tests_fy2025": 200000, "usrds_living_with_kidney_tx": 273041,
                     "source": "S13, S6"},
}

out = Path(__file__).resolve().parent / "tam_inputs.json"
out.write_text(json.dumps(inputs, indent=1))
print("wrote", out)
print("2019-24 CAGR:", {k: round(v * 100, 2) for k, v in hist_cagr.items()})
print("growth:", growth)
