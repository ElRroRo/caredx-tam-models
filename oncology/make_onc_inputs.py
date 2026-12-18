"""Write onc_inputs.json: every input of the HPV ctDNA testing TAM with its source id.

Values marked J are judgement (stated, with the evidence they lean on). Everything else is
copied from the source named. Verification status of each source is in SOURCES[*]["check"].
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

SOURCES = {
    "O1": {"title": "CDC, 'Cancers Caused by HPV' / HPV-associated and HPV-attributable cancers, USCS 2018-2022 (100% of US population): oropharynx 22,585 HPV-associated (M 18,776 / F 3,809), 70% attributable = 16,000 (M 13,600 / F 2,400); anus incl. rectal SCC 8,348, 91% = 7,600 (F 5,300 / M 2,300); cervix 12,287, 91% = 11,100; vulva 4,370, 69% = 3,000; vagina 889, 75% = 700; penis 1,429, 63% = 900; total 49,908 / 39,300",
           "url": "https://www.cdc.gov/cancer/hpv/cases.html"},
    "O2": {"title": "Van Dyne et al., MMWR 2018;67(33):918-924, trends 1999-2015: oropharyngeal SCC +2.7%/yr men, +0.8%/yr women; anal SCC +2.1% men, +2.9% women; cervix -1.6%; vulvar +1.3%; vaginal -0.6%; penile stable",
           "url": "https://www.cdc.gov/mmwr/volumes/67/wr/mm6733a2.htm"},
    "O3": {"title": "Damgacioglu et al., Lancet Reg Health Am 2022 (PMID 34927126): male OPC projected to rise until the mid-2030s, peak annual burden 23,850 cases",
           "url": "https://pubmed.ncbi.nlm.nih.gov/34927126/"},
    "O4": {"title": "Tota et al., J Clin Oncol 2019 (PMID 31026209): US OPC cases projected from 20,124 (2016) to 30,629 (2029), driven by age >=65",
           "url": "https://pubmed.ncbi.nlm.nih.gov/31026209/"},
    "O5": {"title": "Garg/Damgacioglu et al., JNCI 2024 (PMID 38837335): anal SCC burden ~2,150 men / ~4,600 women in 2016-2020 rising to ~2,700 / ~7,000 in 2031-2035",
           "url": "https://pubmed.ncbi.nlm.nih.gov/38837335/"},
    "O6": {"title": "SEER 22 2018-2021 OPC with known p16 status: 19,406 p16+ of 25,759 = 75.3% (PMID 40250084)",
           "url": "https://pubmed.ncbi.nlm.nih.gov/40250084/"},
    "O7": {"title": "HPV+ OPC SEER 2018-2021 (PMID 41525711): 2.7% distant metastases at diagnosis; SEER Stat Facts stage distributions anus (39/38/14/8) and cervix (41/37/16/6) localized/regional/distant/unknown",
           "url": "https://pubmed.ncbi.nlm.nih.gov/41525711/ ; https://seer.cancer.gov/statfacts/html/anus.html ; https://seer.cancer.gov/statfacts/html/cervix.html"},
    "O8": {"title": "Survival/recurrence anchors: RTOG 1016 cisplatin arm 5-yr OS 84.6%, PFS 78.4% (PMID 30449625); NRG-HN002 2-yr PFS 90.5% (PMID 33507809); RTOG 98-11 anal 5-yr DFS 67.8% (PMID 23150707); ACT II 3-yr PFS 73-74% (PMID 23578724); EMBRACE-I cervix 5-yr PFS ~68%; LACC open surgery 3-yr DFS 97.1%",
           "url": "PubMed (PMIDs as listed)"},
    "O9": {"title": "MolDX billing and coding article A58376 (MRD testing for solid tumours, under LCD L38779): NavDx 0356U covered for 'the diagnosis of disease recurrence or relapse in patients with a personal history of cancer for ... HPV-driven oropharyngeal and anal squamous cell cancers'; 'Testing may not be performed more than once in a month'; revision history (verbatim, saved copy): R7 'added Z85.810, Z85.818, and Z85.819 ... effective for 6/26/2023'; R15 (revision dated 12/18/2025, after Naveris's 2025-11-17 announcement) 'revised 2nd sentence to add \u201cand anal squamous cell\u201d ... added Z85.048 ... effective for 1/8/2025'. CareDx Q3 2026 10-Q: NavDx 'a covered service for Medicare beneficiaries since August 2023'",
           "local": "oncology/cms/A58376_full.txt (lines ~8733-8935)",
           "url": "https://www.cms.gov/medicare-coverage-database/view/article.aspx?articleid=58376"},
    "O10": {"title": "Naveris FAQ: 'CMS coverage policy for surveillance allows NavDx testing at the following intervals: HPV+ oropharyngeal cancer: 4 tests per year in years 1 and 2 post-treatment; 2 tests per year in years 3, 4 and 5 ... HPV+ anal cancer: 4 tests per year in years 1, 2 and 3 post-treatment; 2 tests per year in years 4 and 5'; CareDx Q1 2026 deck p.16 '14 tests per patient in the first 5 years of surveillance'",
            "url": "https://naveris.com/faq/ ; presentations/CDNA/2026-04_q1-26-earnings-presentation.pdf"},
    "O11": {"title": "California Head and Neck Consortium consensus (Ho et al., JCO Oncol Pract, PMID 41343754): first test at 3 months; every 3 months years 1-2 and every 6 months years 3-5 (87.9% agreement); pre-treatment baseline when feasible (81.8%)",
            "url": "https://pubmed.ncbi.nlm.nih.gov/41343754/"},
    "O12": {"title": "Real-world use: Hanna et al., CCR 2023 (PMID 37566241) mean 2.6 tests per patient over 27.9-month median follow-up, 79% unknown pre-treatment status; Rettig et al., CCR 2025 (PMID 39715483) median six post-treatment tests over 23 months",
            "url": "https://pubmed.ncbi.nlm.nih.gov/37566241/ ; https://pubmed.ncbi.nlm.nih.gov/39715483/"},
    "O13": {"title": "CareDx Q3 2026 10-Q and Q3 2026 deck: NavDx $12.5M revenue Q3 2026; 15,150 tests, +35% YoY; $823 revenue per test; Q4 2026 guide 15,000-17,000 tests; ADLT $1,800 under 0356U, Medicare-covered since August 2023",
            "url": "SEC EDGAR 0001217234-26-000061", "local": "filings/10-Q/2026-10-29_000121723426000061.pdf ; presentations/CDNA/2026-10_cdna-q3-26-earnings-presentation.pdf"},
    "O14": {"title": "Naveris audited FY2025 financials (CareDx 8-K/A EX-99-1, 2026-09-16): revenue $34,337k; ~37% paid by Medicare; 2025 coverage start moved to 1 day after surgery / 7 days after chemo-radiation. Q1 2026 (EX-99-2): $10,811k, ~38% Medicare",
            "url": "SEC EDGAR 0001217234-26-000052", "local": "filings/8-K_A/2026-09-16_000121723426000052_EX-99-1.pdf, EX-99-2.pdf"},
    "O15": {"title": "CMS Medicare Physician & Other Practitioners by Provider and Service (data.cms.gov), HCPCS 0356U, all US billing NPIs: 2023 700 services / 684 beneficiaries (Naveris Durham NPI 1740906585, the only biller); 2024 4,481 services / 2,871 beneficiaries, avg allowed $1,545. Medicare fee-for-service only; CY2025 not yet released",
            "url": "https://data.cms.gov/data-api/v1/dataset/{2023:0e9f2f2b-7bf9-451a-912c-e02e654dd725 | 2024:92396110-2aed-4d63-a6a2-5d6207d46a29}/data?filter[HCPCS_Cd]=0356U",
            "local": "oncology/cms/naveris_codes.json (pull script cms/pull_naveris.py)"},
    "O16": {"title": "CareDx Q1 2026 deck: H&N aid-to-diagnosis 'Clinically Validated'; anal aid-to-diagnosis 'Evidence Development'; gynecologic 'Planned'. NavDx+Gyn analytical validation for 14 HPV types (PMID 40218175); cervical clinical study: 39.2% sensitivity stage I/II, 90% stage III/IV, 100% specificity (PMID 42000375)",
            "url": "presentations/CDNA/2026-04_q1-26-earnings-presentation.pdf ; https://pubmed.ncbi.nlm.nih.gov/42000375/"},
}

CHECKS = {'O1': 'SUPPORTED: every site row and total matched the CDC page', 'O2': 'SUPPORTED: all six site trends quoted in MMWR text', 'O3': 'SUPPORTED: 23,850 peak, mid-2030s (abstract, men)', 'O4': 'SUPPORTED: 20,124 -> 30,629 in 2029', 'O5': 'SUPPORTED: ~2,700 men / ~7,000 women 2031-35; ~2,150 / ~4,600 2016-20', 'O6': "SUPPORTED (19,406/25,759 = 75.3%, computed; paper's topic is second primaries)", 'O7': 'SUPPORTED: 2.7% distant (cohort also uses UHN/NCC data); SEER stage splits matched', 'O8': 'SUPPORTED for RTOG 1016, NRG-HN002, RTOG 98-11, ACT II PFS; ACT II 3-yr OS not in abstract (not used); EMBRACE/LACC not checked', 'O9': "SUPPORTED: coverage wording and once-a-month limit; revision dates read verbatim from the saved article text (R7 and R15 are dated 1/1/2024 and 12/18/2025; their NavDx items state coverage effective for 6/26/2023 and 1/8/2025)", 'O10': "SUPPORTED: FAQ cadence text and deck p.16 '14 tests per patient'", 'O11': "PARTLY: cadence statement found on Naveris page (87.9% 'agreement'), not in the PubMed abstract; 33 experts / 21 of 33 strong consensus SUPPORTED", 'O12': 'SUPPORTED: mean 2.6 tests, 27.9 months, 79% unknown; median six tests, 23 months', 'O13': 'SUPPORTED: $12.5M, 15,150 (read from chart), +35% vs Naveris-reported 3Q25, $823, Q4 guide 15-17k at ~$825; $1,800 ADLT quote', 'O14': 'SUPPORTED: $34,337k, 37% Medicare; $10,811k, 38%; coverage-start note', 'O15': 'Pulled from data.cms.gov 2026-12-17; re-checked independently (see docs/oncology_tam.md)', 'O16': 'SUPPORTED: deck stages; ~$3B is aid-to-diagnosis TAM for all viral-mediated cancers (management estimate); cervical study figures matched'}

def g(m, f):
    return {"male": m, "female": f}

indications = {
    "opc": {"label": "HPV+ oropharyngeal SCC", "cases_2020": {"male": 13600, "female": 2400}, "cases_src": "O1",
            "growth_hist": g(0.020, 0.005), "growth_src": "J (O2 +2.7%/+0.8% 1999-2015; O3 implies ~1.6%/yr for men 2020->mid-2030s peak)",
            "eligible_share": 0.95, "eligible_src": "J (O7: 97.3% non-metastatic; less frail / non-curative)",
            "surv_rfs": [0.92, 0.87, 0.84, 0.81, 0.79], "surv_src": "J anchored to O8 (RTOG 1016 5-yr PFS 78.4%; NRG-HN002 2-yr PFS 90.5%)"},
    "anal": {"label": "HPV+ anal SCC", "cases_2020": {"female": 5300, "male": 2300}, "cases_src": "O1",
             "growth_hist": {"female": 0.028, "male": 0.015}, "growth_src": "O5 (implied 2018->2033: women 2.84%/yr, men 1.53%/yr)",
             "eligible_share": 0.84, "eligible_src": "J (O7: anus 14% distant, 8% unknown)",
             "surv_rfs": [0.85, 0.78, 0.74, 0.71, 0.68], "surv_src": "J anchored to O8 (RTOG 98-11 5-yr DFS 67.8%; ACT II 3-yr PFS 73-74%)"},
    "gyn": {"label": "HPV+ cervical, vulvar, vaginal (not covered)", "cases_2020": {"cervix": 11100, "vulva_vagina": 3700}, "cases_src": "O1",
            "growth_hist": {"cervix": -0.016, "vulva_vagina": 0.010}, "growth_src": "O2 (cervix -1.6%; vulva +1.3%, vagina -0.6%, blended ~+1.0%)",
            "eligible_share": 0.40, "eligible_src": "J (coverage assumed limited to locally advanced disease, where O16 found 90% sensitivity in stage III/IV vs 39% in stage I/II; O7: cervix 37% regional stage)",
            "surv_rfs": [0.88, 0.82, 0.78, 0.76, 0.74], "surv_src": "J anchored to O8 (EMBRACE-I 5-yr PFS ~68% locally advanced; LACC early-stage 3-yr DFS 97%)"},
}

BASE_CAD = {"opc": [4, 4, 2, 2, 2], "anal": [4, 4, 4, 2, 2], "gyn": [4, 4, 2, 2, 2]}
CONTRACT_CAD = {"opc": [4, 4, 1, 1, 1], "anal": [4, 4, 2, 1, 1], "gyn": [4, 4, 1, 1, 1]}
GROWTH = {
    "base": {"opc": g(0.020, 0.005), "anal": {"female": 0.028, "male": 0.015}, "gyn": {"cervix": -0.016, "vulva_vagina": 0.010}},
    "up":   {"opc": g(0.027, 0.008), "anal": {"female": 0.032, "male": 0.021}, "gyn": {"cervix": -0.010, "vulva_vagina": 0.013}},
    "down": {"opc": g(0.012, 0.000), "anal": {"female": 0.020, "male": 0.010}, "gyn": {"cervix": -0.025, "vulva_vagina": 0.005}},
}
COV_BASE = {"opc": 2023, "anal": 2025}
COV_EXP = {"opc": 2023, "anal": 2025, "gyn": 2029}

def scen(desc, growth, cad, cov, dx=None, hpv=None):
    s = {"description": desc, "growth": GROWTH[growth], "cadence": cad, "covered_from": cov}
    if dx:
        s["diagnostic_tests_per_case"], s["diagnostic_from"] = 1.0, dx
    if hpv:
        s["hpv_share_scale"] = hpv
    return s

UP_HPV = {"opc": round(0.753 / 0.70, 4)}
scenarios = {
    "Base": scen("Covered today: OPC + anal SCC on the MolDX schedule (14 / 16 tests over 5 years); CDC attributable counts; incidence growth near published projections.", "base", BASE_CAD, COV_BASE),
    "Bull": scen("Incidence up + coverage expansion.", "up", BASE_CAD, COV_EXP, dx={"opc": 2028, "anal": 2028}, hpv=UP_HPV),
    "Bear": scen("Incidence down + coverage contraction.", "down", CONTRACT_CAD, COV_BASE),
    "Incidence up only": scen("OPC at historical APC (O2) and SEER p16+ share 75.3% instead of CDC 70% (O6); anal at upper rates.", "up", BASE_CAD, COV_BASE, hpv=UP_HPV),
    "Incidence down only": scen("Slower growth: men's OPC 1.2%/yr, women flat; anal 1.0% / 2.0%.", "down", BASE_CAD, COV_BASE),
    "Coverage expansion only": scen("From 2028 one diagnostic/baseline test per new OPC and anal case (aid-to-diagnosis, O16); from 2029 cervical/vulvar/vaginal surveillance on the OPC schedule.", "base", BASE_CAD, COV_EXP, dx={"opc": 2028, "anal": 2028}),
    "Coverage contraction only": scen("Hypothetical: from 2027 MolDX trims years 3-5 to 1 test a year (anal year 3 to 2).", "base", CONTRACT_CAD, COV_BASE),
}

inp = {
    "as_of": "2026-12-17",
    "unit": "tests (blood draws) per calendar year, US, all payers, clinical ceiling under the MolDX schedule",
    "anchor_year": 2020,
    "policy_start_year": 2027,
    "dx_to_surveillance_lag_years": 0.25,
    "lag_src": "J (diagnosis to end of definitive therapy ~3 months: work-up plus ~7 weeks chemoradiation; coverage starts 1 day after surgery / 7 days after chemo-radiation, O14)",
    "indications": indications,
    "scenarios": scenarios,
    "sources": SOURCES,
}
for k, v in CHECKS.items():
    SOURCES[k]["check"] = v
(HERE / "onc_inputs.json").write_text(json.dumps(inp, indent=1))
print("wrote", HERE / "onc_inputs.json")
