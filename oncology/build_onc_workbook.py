"""Build CDNA_HPV_ctDNA_Testing_TAM_2025-2030.xlsx with live formulas from onc_inputs.json.

House rules: no freeze panes, gridlines hidden on every sheet.
After building, recalc with LibreOffice and compare every scenario total to onc_engine.run().
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import onc_engine as E  # noqa: E402

OUT = HERE.parent / "workbooks" / "CDNA_HPV_ctDNA_Testing_TAM_2025-2030.xlsx"
inp = E.load()
mk_path = HERE / "onc_market.json"
market = json.loads(mk_path.read_text()) if mk_path.exists() else None

CASEY = list(range(2018, 2031))
OUTY = E.YEARS
KM = E.KMAX
IND = list(inp["indications"])
SCEN = list(inp["scenarios"])
SHEET = {"Base": "Calc_Base", "Bull": "Calc_Bull", "Bear": "Calc_Bear", "Incidence up only": "Calc_IncidenceUp",
         "Incidence down only": "Calc_IncidenceDown", "Coverage expansion only": "Calc_CoverageUp",
         "Coverage contraction only": "Calc_CoverageDown"}
LAG = inp["dx_to_surveillance_lag_years"]
W = E.calendar_weights(LAG, 5)

NAVY = "1F3A5F"
F_TITLE = Font(name="Aptos", size=14, bold=True, color=NAVY)
F_SUB = Font(name="Aptos", size=10, italic=True, color="555555")
F_H = Font(name="Aptos", size=10, bold=True, color="FFFFFF")
F_B = Font(name="Aptos", size=10)
F_BB = Font(name="Aptos", size=10, bold=True)
F_IN = Font(name="Aptos", size=10, color="0000CC")
F_SEC = Font(name="Aptos", size=11, bold=True, color=NAVY)
F_SM = Font(name="Aptos", size=8, color="777777")
FILL_H = PatternFill("solid", fgColor=NAVY)
FILL_IN = PatternFill("solid", fgColor="EEF3FA")
FILL_TOT = PatternFill("solid", fgColor="F2F2F2")
NUM = "#,##0;(#,##0);-"
PCT1 = "0.0%;(0.0%);-"
DEC2 = "0.00"
DEC3 = "0.000"


def sheet(wb, name):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    return ws


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = F_TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = F_SUB


def header(ws, row, col, labels):
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=lab)
        c.font, c.fill = F_H, FILL_H
        c.alignment = Alignment(horizontal="center" if i else "left", vertical="center", wrap_text=True)


def put(ws, r, c, v, font=F_B, fmt=None, fill=None, align=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = font
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    if align:
        cell.alignment = Alignment(horizontal=align, vertical="top", wrap_text=True)
    return cell


wb = Workbook()
wb.remove(wb.active)
ws_sum = sheet(wb, "Summary")
ws_in = sheet(wb, "Inputs")

# ======================= Inputs (shared) =======================
title(ws_in, "Shared inputs: new cases, eligibility, survival, calendar timing",
      "Blue = input. Source ids refer to the Sources sheet; J = judgement, with the evidence it leans on.")
header(ws_in, 4, 1, ["Indication / group", "New cases, 2018-22 avg (centred 2020)", "Growth 2020-25 (all scenarios)", "Source (cases)", "Source (growth)"])
CASE_ROW = {}
r = 5
for ind, d in inp["indications"].items():
    for sub, v in d["cases_2020"].items():
        put(ws_in, r, 1, f"{d['label']} - {sub}", F_BB)
        put(ws_in, r, 2, v, F_IN, NUM, FILL_IN)
        put(ws_in, r, 3, d["growth_hist"][sub], F_IN, PCT1, FILL_IN)
        put(ws_in, r, 4, d["cases_src"], F_SM)
        put(ws_in, r, 5, d["growth_src"], F_SM)
        CASE_ROW[(ind, sub)] = r
        r += 1
r += 1
header(ws_in, r, 1, ["Indication", "Share entering surveillance (E)", "S yr1", "S yr2", "S yr3", "S yr4", "S yr5", "Source (E)", "Source (S)"])
r += 1
E_CELL, S_ROW = {}, {}
for ind, d in inp["indications"].items():
    put(ws_in, r, 1, d["label"], F_BB)
    put(ws_in, r, 2, d["eligible_share"], F_IN, PCT1, FILL_IN)
    for j, v in enumerate(d["surv_rfs"]):
        put(ws_in, r, 3 + j, v, F_IN, PCT1, FILL_IN)
    put(ws_in, r, 8, d["eligible_src"], F_SM)
    put(ws_in, r, 9, d["surv_src"], F_SM)
    E_CELL[ind] = f"Inputs!$B${r}"
    S_ROW[ind] = r
    r += 1
r += 1
put(ws_in, r, 1, "S at mid-year of post-treatment year j (log-linear between anchors; S0 = 1)", F_SEC)
r += 1
header(ws_in, r, 1, ["Indication", "j=1", "j=2", "j=3", "j=4", "j=5"])
r += 1
SM_ROW = {}
for ind in IND:
    a = S_ROW[ind]
    put(ws_in, r, 1, inp["indications"][ind]["label"], F_BB)
    put(ws_in, r, 2, f"=SQRT(1*Inputs!C{a})", F_B, DEC3)
    for j in range(1, 5):
        put(ws_in, r, 2 + j, f"=SQRT(Inputs!{L(2 + j)}{a}*Inputs!{L(3 + j)}{a})", F_B, DEC3)
    SM_ROW[ind] = r
    r += 1
r += 1
put(ws_in, r, 1, f"Calendar weights w(k, j): share of post-treatment-year-j tests falling in calendar year k after diagnosis "
                 f"(diagnosis uniform in the year; lag diagnosis -> end of treatment = {LAG} yr, {inp['lag_src']})", F_SEC)
r += 1
put(ws_in, r, 1, "Lag (years)")
put(ws_in, r, 2, LAG, F_IN, DEC2, FILL_IN)
put(ws_in, r, 3, "Weights below are computed from the lag by onc_engine.calendar_weights (numerical integration); change the lag there.", F_SM)
r += 1
header(ws_in, r, 1, ["Calendar k", "j=1", "j=2", "j=3", "j=4", "j=5"])
r += 1
W_ROW = {}
for k in range(KM):
    put(ws_in, r, 1, k, F_B, "0")
    for j in range(5):
        put(ws_in, r, 2 + j, round(W[k][j], 6), F_B, DEC3)
    W_ROW[k] = r
    r += 1
ws_in.column_dimensions["A"].width = 46
for c in "BCDEFG":
    ws_in.column_dimensions[c].width = 14
ws_in.column_dimensions["H"].width = 50
ws_in.column_dimensions["I"].width = 50
ws_in.column_dimensions["D"].width = 14
ws_in.column_dimensions["E"].width = 60


# ======================= Calc sheets =======================
def calc_sheet(sname):
    sc = inp["scenarios"][sname]
    ws = sheet(wb, SHEET[sname])
    title(ws, f"Scenario: {sname}", sc["description"])
    # levers
    put(ws, 4, 1, "Scenario levers (blue = input)", F_SEC)
    header(ws, 5, 1, ["Lever", "Value", "", "", "", "", "Note"])
    rr = 6
    put(ws, rr, 1, "Policy start year (scenario cadence applies from)")
    put(ws, rr, 2, inp["policy_start_year"], F_IN, "0", FILL_IN)
    PSY = f"$B${rr}"
    rr += 1
    put(ws, rr, 1, "Diagnostic / baseline tests per new case (when covered)")
    put(ws, rr, 2, sc.get("diagnostic_tests_per_case", 0.0), F_IN, DEC2, FILL_IN)
    DXN = f"$B${rr}"
    rr += 1
    COVF, DXF, GROW, HPV, CADS, CADB = {}, {}, {}, {}, {}, {}
    for ind in IND:
        lab = inp["indications"][ind]["label"]
        put(ws, rr, 1, f"{lab}: covered from year (blank = never)")
        cf = sc["covered_from"].get(ind)
        put(ws, rr, 2, cf if cf else 9999, F_IN, "0", FILL_IN)
        put(ws, rr, 7, "9999 = not covered in this scenario", F_SM)
        COVF[ind] = f"$B${rr}"
        rr += 1
        put(ws, rr, 1, f"{lab}: diagnostic test covered from (9999 = never)")
        df = sc.get("diagnostic_from", {}).get(ind)
        put(ws, rr, 2, df if df else 9999, F_IN, "0", FILL_IN)
        DXF[ind] = f"$B${rr}"
        rr += 1
        put(ws, rr, 1, f"{lab}: HPV-share scale vs CDC attributable")
        put(ws, rr, 2, sc.get("hpv_share_scale", {}).get(ind, 1.0), F_IN, "0.0000", FILL_IN)
        HPV[ind] = f"$B${rr}"
        rr += 1
        for sub in inp["indications"][ind]["cases_2020"]:
            put(ws, rr, 1, f"{lab} - {sub}: case growth 2026+")
            put(ws, rr, 2, sc["growth"][ind][sub], F_IN, PCT1, FILL_IN)
            GROW[(ind, sub)] = f"$B${rr}"
            rr += 1
        put(ws, rr, 1, f"{lab}: tests per post-treatment year 1-5 (scenario)")
        for j, v in enumerate(sc["cadence"][ind]):
            put(ws, rr, 2 + j, v, F_IN, "0.0", FILL_IN)
        CADS[ind] = rr
        rr += 1
        put(ws, rr, 1, f"{lab}: tests per post-treatment year 1-5 (before policy start = Base)")
        for j, v in enumerate(inp["scenarios"]["Base"]["cadence"][ind]):
            put(ws, rr, 2 + j, v, F_IN, "0.0", FILL_IN)
        CADB[ind] = rr
        rr += 1
    # cases
    rr += 1
    put(ws, rr, 1, "New HPV-attributable cases by year", F_SEC)
    rr += 1
    header(ws, rr, 1, ["Group"] + CASEY)
    YC = {y: L(2 + i) for i, y in enumerate(CASEY)}
    rr += 1
    CASES_TOT = {}
    for ind in IND:
        subrows = []
        for sub in inp["indications"][ind]["cases_2020"]:
            cr = CASE_ROW[(ind, sub)]
            put(ws, rr, 1, f"{inp['indications'][ind]['label']} - {sub}")
            for y in CASEY:
                if y <= 2025:
                    f = f"=Inputs!$B${cr}*(1+Inputs!$C${cr})^({y}-2020)"
                else:
                    f = f"={YC[y - 1]}{rr}*(1+{GROW[(ind, sub)]})"
                put(ws, rr, 2 + CASEY.index(y), f, F_B, NUM)
            subrows.append(rr)
            rr += 1
        put(ws, rr, 1, f"{inp['indications'][ind]['label']} - total x HPV scale", F_BB)
        for y in CASEY:
            c = YC[y]
            put(ws, rr, 2 + CASEY.index(y), "=(" + "+".join(f"{c}{s}" for s in subrows) + f")*{HPV[ind]}", F_BB, NUM, FILL_TOT)
        CASES_TOT[ind] = rr
        rr += 1
    # tests per case by calendar age
    rr += 1
    put(ws, rr, 1, "Tests per new case in calendar year k after diagnosis = E x SUM_j w(k,j) x F(j) x S(j-0.5)", F_SEC)
    rr += 1
    header(ws, rr, 1, ["Indication / cadence"] + [f"k={k}" for k in range(KM)] + ["Total"])
    rr += 1
    TPC = {}
    for ind in IND:
        for tag, crow in (("scen", CADS[ind]), ("base", CADB[ind])):
            put(ws, rr, 1, f"{inp['indications'][ind]['label']} ({'scenario' if tag == 'scen' else 'base'} cadence)")
            for k in range(KM):
                wr = W_ROW[k]
                f = (f"={E_CELL[ind]}*SUMPRODUCT(Inputs!$B${wr}:$F${wr},$B${crow}:$F${crow},"
                     f"Inputs!$B${SM_ROW[ind]}:$F${SM_ROW[ind]})")
                put(ws, rr, 2 + k, f, F_B, DEC3)
            put(ws, rr, 2 + KM, f"=SUM(B{rr}:{L(1 + KM)}{rr})", F_BB, DEC2)
            TPC[(ind, tag)] = rr
            rr += 1
    # tests
    rr += 1
    put(ws, rr, 1, "Tests per calendar year (clinical ceiling)", F_SEC)
    rr += 1
    header(ws, rr, 1, ["Line"] + OUTY)
    OC = {y: L(2 + i) for i, y in enumerate(OUTY)}
    rr += 1
    TOT = {}
    for ind in IND:
        lab = inp["indications"][ind]["label"]
        ct = CASES_TOT[ind]
        put(ws, rr, 1, f"{lab}: surveillance")
        for t in OUTY:
            terms = []
            for k in range(KM):
                col = L(2 + k)
                terms.append(f"{YC[t - k]}${ct}*IF({t}>={PSY},{col}${TPC[(ind, 'scen')]},{col}${TPC[(ind, 'base')]})")
            put(ws, rr, 2 + OUTY.index(t), f"=IF({t}>={COVF[ind]}," + "+".join(terms) + ",0)", F_B, NUM)
        sv = rr
        rr += 1
        put(ws, rr, 1, f"{lab}: diagnostic / baseline")
        for t in OUTY:
            put(ws, rr, 2 + OUTY.index(t), f"=IF(AND({t}>={COVF[ind]},{t}>={DXF[ind]}),{YC[t]}${ct}*{DXN},0)", F_B, NUM)
        dg = rr
        rr += 1
        put(ws, rr, 1, f"{lab}: total", F_BB)
        for t in OUTY:
            c = OC[t]
            put(ws, rr, 2 + OUTY.index(t), f"={c}{sv}+{c}{dg}", F_BB, NUM, FILL_TOT)
        TOT[ind] = rr
        rr += 2
    put(ws, rr, 1, "ALL INDICATIONS", F_BB)
    for t in OUTY:
        c = OC[t]
        put(ws, rr, 2 + OUTY.index(t), "=" + "+".join(f"{c}{TOT[i]}" for i in IND), F_BB, NUM, FILL_TOT)
    TOT["all"] = rr
    ws.column_dimensions["A"].width = 62
    for i in range(2, 2 + len(CASEY)):
        ws.column_dimensions[L(i)].width = 11
    return TOT


CALC = {s: calc_sheet(s) for s in SCEN}

# ======================= Summary =======================
title(ws_sum, "US HPV ctDNA testing TAM (NavDx-type tests), 2025-2030: tests per year, no dollars",
      f"Clinical ceiling: every patient eligible under the MolDX schedule tested on schedule, all payers. As of {inp['as_of']}. Live formulas: edit blue cells on Inputs / Calc sheets.")
header(ws_sum, 5, 1, ["Scenario"] + OUTY + ["CAGR 26-30"])
for i, s in enumerate(SCEN):
    rr = 6 + i
    put(ws_sum, rr, 1, s, F_BB)
    for j, t in enumerate(OUTY):
        put(ws_sum, rr, 2 + j, f"='{SHEET[s]}'!{L(2 + j)}{CALC[s]['all']}", F_B, NUM, FILL_TOT if s == "Base" else None)
    put(ws_sum, rr, 2 + len(OUTY), f"=({L(1 + len(OUTY))}{rr}/C{rr})^(1/4)-1", F_B, PCT1)
rr = 6 + len(SCEN) + 1
put(ws_sum, rr, 1, "Base case by indication", F_SEC)
rr += 1
header(ws_sum, rr, 1, ["Indication"] + OUTY)
rr += 1
for ind in IND:
    put(ws_sum, rr, 1, inp["indications"][ind]["label"], F_BB)
    for j, t in enumerate(OUTY):
        put(ws_sum, rr, 2 + j, f"='{SHEET['Base']}'!{L(2 + j)}{CALC['Base'][ind]}", F_B, NUM)
    rr += 1
rr += 1
notes = [
    "Anal SCC counts from 2025: A58376 revision R15 says the anal indication is \"effective for 1/8/2025\", though it was published only in late 2025 (Naveris announced it 2025-11-17), so little 2025 anal testing could actually be billed.",
    "Gynecologic (cervical/vulvar/vaginal) is not covered today; it appears only in the coverage-expansion scenarios, from 2029, limited to ~40% of cases (locally advanced).",
    "Diagnostic / baseline tests are not covered by Medicare today (coverage is recurrence surveillance only); they appear only in the expansion scenarios, from 2028.",
    "The ceiling counts every eligible patient at the MolDX schedule. Real-world use is far lower: one large study averaged 2.6 tests per patient over 28 months (O12). See Market sheet for NavDx actuals.",
    "Coverage contraction is hypothetical (no proposed MolDX change was found); it tests what trimming years 3-5 to one test a year would do.",
]
for n in notes:
    put(ws_sum, rr, 1, "- " + n, F_SUB)
    rr += 1
ws_sum.column_dimensions["A"].width = 34
for i in range(2, 9):
    ws_sum.column_dimensions[L(i)].width = 12

# ======================= Market =======================
if market:
    ws_m = sheet(wb, "Market")
    title(ws_m, "Observed volumes and share", market.get("subtitle"))
    rr = 4
    for block in market["blocks"]:
        put(ws_m, rr, 1, block["title"], F_SEC)
        rr += 1
        header(ws_m, rr, 1, block["columns"])
        rr += 1
        for row in block["rows"]:
            for j, v in enumerate(row):
                fmt = None
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    fmt = PCT1 if (isinstance(v, float) and abs(v) < 1.5 and v != 0) else NUM
                put(ws_m, rr, 1 + j, v, F_BB if j == 0 else F_B, fmt, align="left" if isinstance(v, str) else None)
            rr += 1
        if block.get("note"):
            put(ws_m, rr, 1, block["note"], F_SUB)
            rr += 1
        rr += 1
    ws_m.column_dimensions["A"].width = 40
    for c in "BCDEFGH":
        ws_m.column_dimensions[c].width = 16
    ws_m.column_dimensions["I"].width = 70

# ======================= Sources =======================
ws_s = sheet(wb, "Sources")
title(ws_s, "Sources", "Every input cites one of these. 'check' = result of the independent source check (2026-12-17).")
header(ws_s, 4, 1, ["Id", "What it says", "Where", "Check"])
for i, (k, v) in enumerate(inp["sources"].items()):
    rr = 5 + i
    put(ws_s, rr, 1, k, F_BB)
    put(ws_s, rr, 2, v["title"], F_B, align="left")
    put(ws_s, rr, 3, v.get("url", "") + ((" | local: " + v["local"]) if v.get("local") else ""), F_SM, align="left")
    put(ws_s, rr, 4, v.get("check", ""), F_SM, align="left")
    ws_s.row_dimensions[rr].height = 64
for c, w in zip("ABCD", (6, 90, 60, 40)):
    ws_s.column_dimensions[c].width = w

wb.save(OUT)
print("saved", OUT)

with tempfile.TemporaryDirectory() as td:
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", td, str(OUT)],
                   check=True, capture_output=True)
    rec = load_workbook(Path(td) / OUT.name, data_only=True)
    ws = rec["Summary"]
    worst = 0.0
    for i, s in enumerate(SCEN):
        ref = E.run(inp, s)
        for j, t in enumerate(OUTY):
            xl = ws.cell(row=6 + i, column=2 + j).value
            if xl is None:
                raise SystemExit(f"blank cell {s} {t}")
            worst = max(worst, abs(xl - ref["total"][t]["total"]) / ref["total"][t]["total"])
        print(f"{s:<28}" + "".join(f"{ws.cell(row=6 + i, column=2 + j).value:>10,.0f}" for j in range(len(OUTY))))
    errs = [(sh.title, c.coordinate, c.value) for sh in rec for row in sh.iter_rows() for c in row
            if isinstance(c.value, str) and c.value.startswith(("#", "Err:"))]
    print("max relative diff workbook vs engine:", f"{worst:.2e}", "| error cells:", errs[:5])
