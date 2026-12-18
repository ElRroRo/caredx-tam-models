"""Build CDNA_Transplant_Testing_TAM workbook with live formulas from tam_inputs.json.

House rules: no freeze panes, gridlines hidden on every sheet.
After building, recalc with LibreOffice and compare every scenario total to tam_engine.run().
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
import tam_engine  # noqa: E402

OUT = HERE.parent / "workbooks" / "CDNA_Transplant_Testing_TAM_2025-2030.xlsx"
inp = json.loads((HERE / "tam_inputs.json").read_text())

HIST = list(range(2013, 2026))
ALLY = list(range(2013, 2031))
OUTY = list(range(2025, 2031))
K = inp["max_graft_age"]
ORG = ["kidney", "heart", "lung"]
SEGS = [("kidney_dd", "kidney", "Kidney, deceased donor"), ("kidney_ld", "kidney", "Kidney, living donor"),
        ("heart", "heart", "Heart"), ("lung", "lung", "Lung")]
SCEN = list(inp["scenarios"])
SHEET = {"Base": "Calc_Base", "Bull": "Calc_Bull", "Bear": "Calc_Bear", "Supply up only": "Calc_SupplyUp",
         "Supply down only": "Calc_SupplyDown", "Coverage expansion only": "Calc_CoverageUp",
         "Coverage contraction only": "Calc_CoverageDown"}

# ---------- style ----------
NAVY = "1F3A5F"
F_TITLE = Font(name="Aptos", size=14, bold=True, color=NAVY)
F_SUB = Font(name="Aptos", size=10, italic=True, color="555555")
F_H = Font(name="Aptos", size=10, bold=True, color="FFFFFF")
F_B = Font(name="Aptos", size=10)
F_BB = Font(name="Aptos", size=10, bold=True)
F_IN = Font(name="Aptos", size=10, color="0000CC")  # blue = hard-coded sourced input
F_SEC = Font(name="Aptos", size=11, bold=True, color=NAVY)
FILL_H = PatternFill("solid", fgColor=NAVY)
FILL_IN = PatternFill("solid", fgColor="EEF3FA")
FILL_TOT = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
B_BOT = Border(bottom=THIN)
NUM = "#,##0;(#,##0);-"
PCT1 = "0.0%;(0.0%);-"
PCT2 = "0.00%"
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


def header(ws, row, col, labels, width=None):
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
ws_sc = sheet(wb, "Scenarios")
ws_fl = sheet(wb, "Flows")
ws_sv = sheet(wb, "Survival")

# ======================= Flows =======================
title(ws_fl, "US transplant flows (all ages, OPTN/SRTR basis)",
      "Blue = sourced input. Kidney includes simultaneous pancreas-kidney; heart and lung each include heart-lung. Source row under each series.")
header(ws_fl, 4, 1, ["Series"] + HIST)
FLROW = {}
r = 5
for o in ORG:
    put(ws_fl, r, 1, f"{o.capitalize()} transplants", F_BB)
    vals, srcs = inp["flows"][o]["values"], inp["flows"][o]["source"]
    for j, y in enumerate(HIST):
        v = vals.get(str(y))
        if o == "kidney" and y == 2025:
            put(ws_fl, r, 2 + j, "=ROUND(Flows!M5*27573/(27573+102),0)", F_B, NUM)
        elif v is not None:
            put(ws_fl, r, 2 + j, v, F_IN, NUM, FILL_IN)
        else:
            put(ws_fl, r, 2 + j, "n/p", F_SUB, align="center")
        put(ws_fl, r + 1, 2 + j, srcs.get(str(y), "not published; see Calc sheets"), Font(name="Aptos", size=8, color="777777"),
            align="center")
    put(ws_fl, r + 1, 1, "source", Font(name="Aptos", size=8, italic=True, color="777777"))
    FLROW[o] = r
    r += 3
put(ws_fl, r, 1, "Kidney living-donor share", F_BB)
lds = inp["kidney_ld_share"]["values"]
for j, y in enumerate(HIST):
    put(ws_fl, r, 2 + j, lds[str(y)], F_IN, PCT1, FILL_IN)
put(ws_fl, r + 1, 1, "source", Font(name="Aptos", size=8, italic=True, color="777777"))
put(ws_fl, r + 1, 2, inp["kidney_ld_share"]["source"], Font(name="Aptos", size=8, color="777777"))
FLROW["ld"] = r
r += 3
put(ws_fl, r, 1, "2019-24 CAGR (drives growth cases)", F_BB)
for i, o in enumerate(ORG):
    put(ws_fl, r + 1 + i, 1, o.capitalize())
    put(ws_fl, r + 1 + i, 2, f"=(Flows!M{FLROW[o]}/Flows!H{FLROW[o]})^(1/5)-1", F_B, PCT2)
FLCAGR = {o: f"Flows!$B${r + 1 + i}" for i, o in enumerate(ORG)}
put(ws_fl, r + 5, 1, inp["flow_note"], F_SUB)
put(ws_fl, r + 7, 1, "Heart-lung transplants in both heart and lung totals, 2024 (S18)", F_BB)
put(ws_fl, r + 7, 2, inp["heart_lung_overlap_2024"], F_IN, NUM, FILL_IN)
put(ws_fl, r + 8, 1, "Lung flow factor (heart-lung kept under heart)", F_BB)
put(ws_fl, r + 8, 2, f"=1-B{r + 7}/Flows!{L(2 + HIST.index(2024))}{FLROW['lung']}", F_B, "0.0000")
HLF = f"Flows!$B${r + 8}"
put(ws_fl, r + 9, 1, inp["heart_lung_note"], F_SUB)
ws_fl.column_dimensions["A"].width = 34
for j in range(len(HIST)):
    ws_fl.column_dimensions[L(2 + j)].width = 13

# ======================= Survival =======================
title(ws_sv, "Survival anchors and S(k+0.5)",
      inp["survival_method"] + " Heart and lung use patient survival as a proxy for graft survival.")
header(ws_sv, 4, 1, ["Segment", "1-yr", "3-yr", "5-yr", "10-yr", "Kind", "Source"])
SVROW = {}
for i, (seg, organ, lab) in enumerate(SEGS):
    rr = 5 + i
    sd = inp["survival"][seg]
    put(ws_sv, rr, 1, lab, F_BB)
    for col, key in ((2, "1"), (3, "3"), (4, "5"), (5, "10")):
        if key in sd["anchors"]:
            put(ws_sv, rr, col, sd["anchors"][key], F_IN, PCT1, FILL_IN)
        else:
            put(ws_sv, rr, col, "-", F_SUB, align="center")
    put(ws_sv, rr, 6, sd["kind"])
    put(ws_sv, rr, 7, sd["source"], Font(name="Aptos", size=9), align="left")
    SVROW[seg] = rr
header(ws_sv, 11, 1, ["Calendar age k", "Age used (k+0.5)"] + [s[2] for s in SEGS])
SVCOL = {}
for k in range(K):
    rr = 12 + k
    put(ws_sv, rr, 1, k, F_B, "0")
    put(ws_sv, rr, 2, f"=A{rr}+0.5", F_B, "0.0")
    x = f"$B{rr}"
    for j, (seg, organ, lab) in enumerate(SEGS):
        a = SVROW[seg]
        s1, s3, s5, s10 = f"$B${a}", f"$C${a}", f"$D${a}", f"$E${a}"
        if "10" in inp["survival"][seg]["anchors"]:
            f = (f"=IF({x}<=1,{s1}^{x},IF({x}<=5,{s1}*({s5}/{s1})^(({x}-1)/4),"
                 f"IF({x}<=10,{s5}*({s10}/{s5})^(({x}-5)/5),{s10}*({s10}/{s5})^(({x}-10)/5))))")
        elif "3" in inp["survival"][seg]["anchors"]:
            f = (f"=IF({x}<=1,{s1}^{x},IF({x}<=3,{s1}*({s3}/{s1})^(({x}-1)/2),"
                 f"IF({x}<=5,{s3}*({s5}/{s3})^(({x}-3)/2),{s5}*({s5}/{s3})^(({x}-5)/2))))")
        else:
            f = f"=IF({x}<=1,{s1}^{x},IF({x}<=5,{s1}*({s5}/{s1})^(({x}-1)/4),{s5}*({s5}/{s1})^(({x}-5)/4)))"
        put(ws_sv, rr, 3 + j, f, F_B, DEC3)
        SVCOL[seg] = L(3 + j)
ws_sv.column_dimensions["A"].width = 24
for c in "BCDEF":
    ws_sv.column_dimensions[c].width = 15
ws_sv.column_dimensions["G"].width = 90

# kidney grafts older than the window: USRDS prevalent pool minus the model's 2023 stock at graft ages 0-9 (Base flows)
OSR = 12 + K + 2
put(ws_sv, OSR, 1, "Kidney grafts older than the 10-year window (for-cause only)", F_SEC)
header(ws_sv, OSR + 1, 1, ["Graft age k (2023)", "Transplant year", "Kidney flow", "LD share", "Alive 2023"])
for k in range(K):
    rr = OSR + 2 + k
    y = 2023 - k
    hc = L(2 + HIST.index(y))
    put(ws_sv, rr, 1, k, F_B, "0")
    put(ws_sv, rr, 2, y, F_B, "0")
    put(ws_sv, rr, 3, f"=Flows!{hc}{FLROW['kidney']}", F_B, NUM)
    put(ws_sv, rr, 4, f"=Flows!{hc}{FLROW['ld']}", F_B, PCT1)
    put(ws_sv, rr, 5, f"=C{rr}*((1-D{rr})*${SVCOL['kidney_dd']}${12 + k}+D{rr}*${SVCOL['kidney_ld']}${12 + k})", F_B, NUM)
r_end = OSR + 2 + K
put(ws_sv, r_end, 1, "Model stock, graft age 0-9, 2023", F_BB)
put(ws_sv, r_end, 5, f"=SUM(E{OSR + 2}:E{r_end - 1})", F_BB, NUM)
put(ws_sv, r_end + 1, 1, "USRDS people living with a functioning kidney transplant (S6)", F_BB)
put(ws_sv, r_end + 1, 5, inp["check_values"]["usrds_living_with_kidney_tx"], F_IN, NUM, FILL_IN)
put(ws_sv, r_end + 2, 1, "Kidney grafts older than 10 years (held flat 2025-30)", F_BB)
put(ws_sv, r_end + 2, 5, f"=E{r_end + 1}-E{r_end}", F_BB, NUM, FILL_TOT)
OLD_STOCK = f"Survival!$E${r_end + 2}"
WIN2023 = f"Survival!$E${r_end}"
put(ws_sv, r_end + 3, 1, inp["old_kidney_stock_note"], F_SUB)

# ======================= Scenarios =======================
title(ws_sc, "Scenario levers and testing cadence",
      "Tests per surviving recipient by post-transplant year. Blue = input (sourced or stated assumption; see Assumptions).")
put(ws_sc, 4, 1, "Global parameters", F_SEC)
glob = [("Policy start year (coverage scenarios apply from)", inp["policy_start_year"], "0", "A6"),
        ("Year-1 calendar share f1", inp["year1_calendar_share"], DEC2, "A4"),
        ("Graft-age window (years)", K, "0", "A5"),
        ("For-cause tests per kidney graft older than 10 years, per year", inp["old_kidney_for_cause_rate"], DEC3, "A5")]
G = {}
for i, (lab, v, fmt, src) in enumerate(glob):
    put(ws_sc, 5 + i, 1, lab)
    put(ws_sc, 5 + i, 3, v, F_IN, fmt, FILL_IN)
    put(ws_sc, 5 + i, 4, src, F_SUB)
    G[i] = f"Scenarios!$C${5 + i}"
G_START, G_F1, G_K, G_OLDFC = G[0], G[1], G[2], G[3]
header(ws_sc, 10, 1, ["For-cause tests per recipient (Base, x scenario multiplier)", "", "Organ"] + [f"Yr {j}" for j in range(1, K + 1)] + ["Basis"])
FC_SRC = {"kidney": "A3: S16 CareDx ~7 tests/patient in yrs 1-3, ~50% for-cause -> 3.5 split 2:1:1; yrs 4-10 0.25/yr",
          "heart": "A3: S5 ~17% 1-yr rejection x 2.9 work-ups per rejection (S17); later years half",
          "lung": "A3: S4 ~10% 1-yr rejection x 2.9 work-ups per rejection (S17); later years half"}
FCROW = {}
for i, o in enumerate(ORG):
    rr_ = 11 + i
    put(ws_sc, rr_, 1, o.capitalize(), F_BB)
    put(ws_sc, rr_, 3, o)
    for j in range(K):
        put(ws_sc, rr_, 4 + j, inp["scenarios"]["Base"]["cadence"][o]["for_cause"][j], F_IN, DEC3, FILL_IN)
    put(ws_sc, rr_, 4 + K, FC_SRC[o], Font(name="Aptos", size=9), align="left")
    FCROW[o] = rr_

put(ws_sc, 15, 1, "Surveillance cadence cases (tests per surviving recipient)", F_SEC)
header(ws_sc, 16, 1, ["Key", "Case", "Organ"] + [f"Yr {j}" for j in range(1, K + 1)] + ["Basis"])
CAD_SRC = {"lcd": "S8 caps (yr1, yrs 2-3); A1 yrs 4-5; S9 nothing past yr 5",
           "expand": "S12 ARTS kidney yr1 = 7; A2 annual surveillance yrs 6-10 if a test meets S9 criteria",
           "contract": "S10 draft LCD 2/yr after yr 1; A7 none after yr 3"}
cad_cases = {}
for sname, s in inp["scenarios"].items():
    cad_cases[s["cadence_case"]] = s
rr = 17
CAD_FIRST = rr
for case in ("lcd", "expand", "contract"):
    s = cad_cases[case]
    for o in ORG:
        put(ws_sc, rr, 1, f"{case}|{o}", Font(name="Aptos", size=8, color="777777"))
        put(ws_sc, rr, 2, case)
        put(ws_sc, rr, 3, o)
        for j in range(K):
            put(ws_sc, rr, 4 + j, s["cadence"][o]["surveillance"][j], F_IN, "0", FILL_IN)
        put(ws_sc, rr, 4 + K, CAD_SRC[case], Font(name="Aptos", size=9), align="left")
        rr += 1
CAD_LAST = rr - 1
CADRNG = f"Scenarios!$D${CAD_FIRST}:${L(3 + K)}${CAD_LAST}"
CADKEY = f"Scenarios!$A${CAD_FIRST}:$A${CAD_LAST}"

rr += 1
put(ws_sc, rr, 1, "Scenario definitions", F_SEC)
rr += 1
header(ws_sc, rr, 1, ["Scenario", "Flow case", "Kidney growth", "Heart growth", "Lung growth", "Cadence case",
                      "For-cause x", "Description"])
SC_FIRST = rr + 1
gref = {"base": {o: f"{FLCAGR[o]}/2" for o in ORG}, "up": {o: FLCAGR[o] for o in ORG},
        "down": {"kidney": "-0.01", "heart": "0", "lung": "0"}}
for i, (sname, s) in enumerate(inp["scenarios"].items()):
    row = SC_FIRST + i
    put(ws_sc, row, 1, sname, F_BB)
    put(ws_sc, row, 2, s["flow_case"])
    for j, o in enumerate(ORG):
        put(ws_sc, row, 3 + j, f"=ROUND({gref[s['flow_case']][o]},4)", F_B, PCT2)
    put(ws_sc, row, 6, s["cadence_case"])
    put(ws_sc, row, 7, s["for_cause_multiplier"], F_IN, DEC2, FILL_IN)
    put(ws_sc, row, 8, s["description"], Font(name="Aptos", size=9), align="left")
    ws_sc.row_dimensions[row].height = 30
SC_LAST = SC_FIRST + len(SCEN) - 1
SCNAME = f"Scenarios!$A${SC_FIRST}:$A${SC_LAST}"
put(ws_sc, SC_LAST + 2, 1, "Growth rules: base = half the 2019-24 CAGR, up = the full 2019-24 CAGR, down = kidney -1%/yr with heart and lung flat (A8).", F_SUB)
PAYR = SC_LAST + 4
header(ws_sc, PAYR, 1, ["Payable share of the clinical ceiling (A12)", "Organ", "Share", "Basis"])
PAY = {}
for i, o in enumerate(ORG):
    put(ws_sc, PAYR + 1 + i, 1, o.capitalize(), F_BB)
    put(ws_sc, PAYR + 1 + i, 2, o)
    put(ws_sc, PAYR + 1 + i, 3, inp["payable_share"][o], F_IN, PCT1, FILL_IN)
    put(ws_sc, PAYR + 1 + i, 4, {"kidney": "S19 AlloSure Kidney covered lives", "heart": "S19 AlloMap covered lives (AlloSure Heart alone 40%)", "lung": "S19 AlloSure Lung covered lives"}[o], F_SUB)
    PAY[o] = f"Scenarios!$C${PAYR + 1 + i}"
ws_sc.column_dimensions["A"].width = 44
for c in range(2, 4 + K):
    ws_sc.column_dimensions[L(c)].width = 11
ws_sc.column_dimensions[L(4 + K)].width = 60
ws_sc.column_dimensions["H"].width = max(ws_sc.column_dimensions["H"].width or 0, 11)


# ======================= Calc sheets =======================
def sc_lookup(col, name_cell):
    return f"INDEX(Scenarios!${col}${SC_FIRST}:${col}${SC_LAST},MATCH({name_cell},{SCNAME},0))"


RES = {}  # (scenario, seg, metric) -> {year: cellref}
ALIVE0 = {}
for sname in SCEN:
    ws = sheet(wb, SHEET[sname])
    title(ws, f"Cohort engine: {sname}",
          "Tests_t = sum over graft age k of Transplants[t-k] x S(k+0.5) x Fcal(k). All formulas; inputs live on Flows, Survival, Scenarios.")
    put(ws, 3, 1, "Scenario")
    put(ws, 3, 3, sname, F_BB)
    nm = "$C$3"
    put(ws, 4, 1, "Kidney growth")
    put(ws, 4, 3, "=" + sc_lookup("C", nm), F_B, PCT2)
    put(ws, 5, 1, "Heart growth")
    put(ws, 5, 3, "=" + sc_lookup("D", nm), F_B, PCT2)
    put(ws, 6, 1, "Lung growth")
    put(ws, 6, 3, "=" + sc_lookup("E", nm), F_B, PCT2)
    put(ws, 7, 1, "Cadence case")
    put(ws, 7, 3, "=" + sc_lookup("F", nm))
    put(ws, 8, 1, "For-cause multiplier")
    put(ws, 8, 3, "=" + sc_lookup("G", nm), F_B, DEC2)
    put(ws, 9, 1, "Base heart / lung growth (2025 bridge)")
    put(ws, 9, 3, f"=INDEX(Scenarios!$D${SC_FIRST}:$D${SC_LAST},MATCH(\"Base\",{SCNAME},0))", F_B, PCT2)
    put(ws, 9, 4, f"=INDEX(Scenarios!$E${SC_FIRST}:$E${SC_LAST},MATCH(\"Base\",{SCNAME},0))", F_B, PCT2)
    put(ws, 9, 5, f"=INDEX(Scenarios!$G${SC_FIRST}:$G${SC_LAST},MATCH(\"Base\",{SCNAME},0))", F_B, DEC2)
    put(ws, 9, 6, "<- Base for-cause multiplier", F_SUB)

    # flows
    put(ws, 11, 1, "Transplants by segment", F_SEC)
    header(ws, 12, 1, ["Segment", ""] + ALLY)
    FR = {"kidney": 13, "ld": 14, "kidney_dd": 15, "kidney_ld": 16, "heart": 17, "lung": 18}
    labs = {"kidney": "Kidney (all)", "ld": "Living-donor share", "kidney_dd": "Kidney, deceased donor",
            "kidney_ld": "Kidney, living donor", "heart": "Heart", "lung": "Lung"}
    for key, row in FR.items():
        put(ws, row, 1, labs[key], F_BB if key in ("kidney", "heart", "lung") else F_B)
    for j, y in enumerate(ALLY):
        c = 3 + j
        col = L(c)
        prev = L(c - 1)
        hc = L(2 + HIST.index(y)) if y in HIST else None
        # kidney all
        if y <= 2025:
            put(ws, 13, c, f"=Flows!{hc}{FLROW['kidney']}", F_B, NUM)
            put(ws, 14, c, f"=Flows!{hc}{FLROW['ld']}", F_B, PCT1)
        else:
            put(ws, 13, c, f"={prev}13*(1+$C$4)", F_B, NUM)
            put(ws, 14, c, f"={prev}14", F_B, PCT1)
        put(ws, 15, c, f"={col}13*(1-{col}14)", F_B, NUM)
        put(ws, 16, c, f"={col}13*{col}14", F_B, NUM)
        for o, row, gcell, bcell in (("heart", 17, "$C$5", "$C$9"), ("lung", 18, "$C$6", "$D$9")):
            if y <= 2024:
                put(ws, row, c, f"=Flows!{hc}{FLROW[o]}" + (f"*{HLF}" if o == "lung" else ""), F_B, NUM)
            elif y == 2025:
                put(ws, row, c, f"={prev}{row}*(1+{bcell})", F_B, NUM)
            else:
                put(ws, row, c, f"={prev}{row}*(1+{gcell})", F_B, NUM)

    # cadence (vertical, i = 0..K-1 is post-tx year i+1 and calendar age k=i)
    put(ws, 20, 1, "Cadence: per post-transplant year F(j) and per calendar age Fcal(k)", F_SEC)
    sub = ["F surv", "F surv base", "F fc", "F fc base", "Fcal surv", "Fcal surv base", "Fcal fc", "Fcal fc base"]
    CADC = {}
    for oi, o in enumerate(ORG):
        c0 = 3 + oi * 8
        header(ws, 21, c0, [f"{o} {h}" for h in sub])
        CADC[o] = c0
    header(ws, 21, 1, ["j / k", ""])
    for i in range(K):
        row = 22 + i
        put(ws, row, 1, f"j={i + 1} / k={i}", F_B)
        for o in ORG:
            c0 = CADC[o]
            put(ws, row, c0, f"=INDEX({CADRNG},MATCH($C$7&\"|{o}\",{CADKEY},0),{i + 1})", F_B, DEC2)
            put(ws, row, c0 + 1, f"=INDEX({CADRNG},MATCH(\"lcd|{o}\",{CADKEY},0),{i + 1})", F_B, DEC2)
            fcell = f"Scenarios!${L(4 + i)}${FCROW[o]}"
            put(ws, row, c0 + 2, f"={fcell}*$C$8", F_B, DEC3)
            put(ws, row, c0 + 3, f"={fcell}*$E$9", F_B, DEC3)
            for m in range(4):
                src = L(c0 + m)
                if i == 0:
                    f = f"={G_F1}*{src}22"
                elif i == 1:
                    f = f"=(1-{G_F1})*{src}22+0.5*{src}23"
                else:
                    f = f"=0.5*{src}{row - 1}+0.5*{src}{row}"
                put(ws, row, c0 + 4 + m, f, F_B, DEC3)

    # alive + tests
    put(ws, 33, 1, "Surviving recipients by graft age (rows k) and calendar year (columns)", F_SEC)
    row = 34
    RES_ROWS = {}
    for seg, organ, lab in SEGS:
        header(ws, row, 1, [lab, "k"] + OUTY)
        first = row + 1
        for k in range(K):
            rr = first + k
            put(ws, rr, 2, k, F_B, "0")
            for j, t in enumerate(OUTY):
                c = 3 + j
                vint_col = L(3 + ALLY.index(t - k))
                put(ws, rr, c, f"={vint_col}{FR[seg]}*Survival!${SVCOL[seg]}${12 + k}", F_B, NUM)
        last = first + K - 1
        # tests
        c0 = CADC[organ]
        fs, fsb, ff, ffb = (f"${L(c0 + 4 + m)}$22:${L(c0 + 4 + m)}${21 + K}" for m in range(4))
        rs, rf, rt, r04 = last + 1, last + 2, last + 3, last + 4
        put(ws, rs, 1, "Surveillance tests", F_BB)
        put(ws, rf, 1, "For-cause tests", F_BB)
        put(ws, rt, 1, "Total tests", F_BB)
        put(ws, r04, 1, "Recipients at graft age 0-4", F_B)
        for j, t in enumerate(OUTY):
            c = 3 + j
            col = L(c)
            rng = f"{col}{first}:{col}{last}"
            put(ws, rs, c, f"=IF({t}>={G_START},SUMPRODUCT({rng},{fs}),SUMPRODUCT({rng},{fsb}))", F_BB, NUM, FILL_TOT)
            put(ws, rf, c, f"=IF({t}>={G_START},SUMPRODUCT({rng},{ff}),SUMPRODUCT({rng},{ffb}))", F_BB, NUM, FILL_TOT)
            put(ws, rt, c, f"={col}{rs}+{col}{rf}", F_BB, NUM, FILL_TOT)
            put(ws, r04, c, f"=SUM({col}{first}:{col}{first + 4})", F_B, NUM)
            for metric, rrr in (("surveillance", rs), ("for_cause", rf), ("total", rt), ("recipients_0_4", r04)):
                RES.setdefault((sname, seg, metric), {})[t] = f"'{SHEET[sname]}'!{col}{rrr}"
        row = r04 + 2
    put(ws, row, 1, "Kidney grafts older than 10 years: for-cause tests", F_BB)
    header(ws, row + 1, 1, ["Line", ""] + OUTY)
    put(ws, row + 2, 1, "For-cause tests (stock x rate x multiplier)", F_BB)
    for j, t in enumerate(OUTY):
        c = 3 + j
        col = L(c)
        put(ws, row + 2, c, f"={OLD_STOCK}*{G_OLDFC}*IF({t}>={G_START},$C$8,$E$9)", F_BB, NUM, FILL_TOT)
        for metric in ("for_cause", "total"):
            RES.setdefault((sname, "kidney_old", metric), {})[t] = f"'{SHEET[sname]}'!{col}{row + 2}"
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 6
    for c in range(3, 3 + max(len(ALLY), 24)):
        ws.column_dimensions[L(c)].width = 11


def seg_sum(sname, segs, metric, t):
    return "+".join(RES[(sname, s, metric)][t] for s in segs if (sname, s, metric) in RES)


ORGSEGS = {"kidney": ["kidney_dd", "kidney_ld", "kidney_old"], "heart": ["heart"], "lung": ["lung"]}
ALLSEGS = ["kidney_dd", "kidney_ld", "kidney_old", "heart", "lung"]

# ======================= Summary =======================
ws = ws_sum
title(ws, "US transplant rejection-testing TAM: test volumes 2025-2030E",
      f"Unit: {inp['unit']}. Kidney + heart + lung, all US recipients, all payers, at Medicare MolDX coverage frequency. As of {inp['as_of']}. No dollar values.")
put(ws, 4, 1, "1. Total addressable tests by scenario", F_SEC)
header(ws, 5, 1, ["Scenario"] + [f"{t}{'' if t == 2025 else 'E'}" for t in OUTY] + ["CAGR 25-30", "2030 vs Base"])
for i, sname in enumerate(SCEN):
    rr = 6 + i
    put(ws, rr, 1, sname, F_BB if sname in ("Base", "Bull", "Bear") else F_B)
    for j, t in enumerate(OUTY):
        put(ws, rr, 2 + j, "=" + seg_sum(sname, ALLSEGS, "total", t), F_BB if sname == "Base" else F_B, NUM,
            FILL_TOT if sname == "Base" else None)
    put(ws, rr, 8, f"=(G{rr}/B{rr})^(1/5)-1", F_B, PCT1)
    put(ws, rr, 9, f"=G{rr}/G$6-1", F_B, PCT1)
    ws.cell(row=rr, column=1).border = B_BOT
SUM_END = 6 + len(SCEN) - 1

r0 = SUM_END + 2
put(ws, r0, 1, "2. Base case by organ", F_SEC)
header(ws, r0 + 1, 1, ["Organ"] + [f"{t}{'' if t == 2025 else 'E'}" for t in OUTY] + ["CAGR 25-30", "Share 2030"])
for i, o in enumerate(ORG + ["Total"]):
    rr = r0 + 2 + i
    segs = ALLSEGS if o == "Total" else ORGSEGS[o]
    put(ws, rr, 1, o.capitalize(), F_BB)
    for j, t in enumerate(OUTY):
        put(ws, rr, 2 + j, "=" + seg_sum("Base", segs, "total", t), F_BB if o == "Total" else F_B, NUM,
            FILL_TOT if o == "Total" else None)
    put(ws, rr, 8, f"=(G{rr}/B{rr})^(1/5)-1", F_B, PCT1)
    put(ws, rr, 9, f"=G{rr}/G${r0 + 5}", F_B, PCT1)

r1 = r0 + 8
put(ws, r1, 1, "3. Base case: surveillance vs for-cause", F_SEC)
header(ws, r1 + 1, 1, ["Component"] + [f"{t}{'' if t == 2025 else 'E'}" for t in OUTY])
for i, (m, lab) in enumerate((("surveillance", "Surveillance (scheduled)"), ("for_cause", "For-cause (suspected rejection)"))):
    rr = r1 + 2 + i
    put(ws, rr, 1, lab)
    for j, t in enumerate(OUTY):
        put(ws, rr, 2 + j, "=" + seg_sum("Base", ALLSEGS, m, t), F_B, NUM)

r2 = r1 + 5
put(ws, r2, 1, "4. Base case drivers", F_SEC)
header(ws, r2 + 1, 1, ["Driver"] + [f"{t}{'' if t == 2025 else 'E'}" for t in OUTY])
drv = [("Kidney transplants", "'Calc_Base'!{c}13"), ("Heart transplants", "'Calc_Base'!{c}17"),
       ("Lung transplants", "'Calc_Base'!{c}18")]
for i, (lab, tmpl) in enumerate(drv):
    rr = r2 + 2 + i
    put(ws, rr, 1, lab)
    for j, t in enumerate(OUTY):
        put(ws, rr, 2 + j, "=" + tmpl.format(c=L(3 + ALLY.index(t))), F_B, NUM)
for i, (o, lab) in enumerate((("kidney", "Kidney recipients, graft age 0-4"), ("heart", "Heart recipients, graft age 0-4"),
                              ("lung", "Lung recipients, graft age 0-4"))):
    rr = r2 + 5 + i
    put(ws, rr, 1, lab)
    for j, t in enumerate(OUTY):
        put(ws, rr, 2 + j, "=" + seg_sum("Base", ORGSEGS[o], "recipients_0_4", t), F_B, NUM)

r3 = r2 + 10
put(ws, r3, 1, "5. Cross-checks", F_SEC)
header(ws, r3 + 1, 1, ["Check", "Value", "Note"])
cv = inp["check_values"]
checks = [
    ("CareDx tests FY2025 (S13)", cv["caredx_tests_fy2025"], NUM, "10-K: 'approximately 200,000 commercial tests' in 2025 (NavDx acquired 2026)"),
    ("CareDx FY2025 tests / Base 2025 TAM", "=B{p}/B6", PCT1, "CareDx alone; Natera Prospera and Eurofins TRAC volumes are not disclosed"),
    ("USRDS people living with a kidney transplant (S6)", cv["usrds_living_with_kidney_tx"], NUM, "End-2023/2024 (USRDS text gives both years)"),
    ("Model kidney recipients at graft age 0-9, 2025", "=" + "+".join(f"SUM('Calc_Base'!C{0}:C{1})" for _ in [0]), NUM, "Share of the prevalent pool inside the 10-year window"),
]
for i, (lab, v, fmt, note) in enumerate(checks):
    rr = r3 + 2 + i
    put(ws, rr, 1, lab)
    if isinstance(v, str) and "{p}" in v:
        v = v.format(p=r3 + 2)
    put(ws, rr, 2, v, F_IN if not isinstance(v, str) else F_B, fmt)
    put(ws, rr, 3, note, F_SUB)
# kidney alive 0-9 in 2025: DD block + LD block, column C (2025) in Calc_Base
# blocks: first block starts at row 35 (header 34), K rows; next block after +K+5 rows
blk = 34
kid_rows = []
for seg, organ, lab in SEGS:
    first = blk + 1
    if organ == "kidney":
        kid_rows.append((first, first + K - 1))
    blk = first + K - 1 + 4 + 2
ws.cell(row=r3 + 5, column=2).value = "=" + "+".join(f"SUM('Calc_Base'!C{a}:C{b})" for a, b in kid_rows)
put(ws, r3 + 6, 1, "Model kidney window 2023 / USRDS pool (same basis)")
put(ws, r3 + 6, 2, f"={WIN2023}/B{r3 + 4}", F_B, PCT1)
put(ws, r3 + 6, 3, "USRDS count treated as end-2023; the rest of the pool enters as for-cause only (Survival sheet)", F_SUB)

r5 = r3 + 9
put(ws, r5, 1, "6. Payable view: clinical ceiling x Medicare+commercial covered lives (A12)", F_SEC)
header(ws, r5 + 1, 1, ["Scenario"] + [f"{t}{'' if t == 2025 else 'E'}" for t in OUTY] + ["Payable / ceiling 2030"])
for i, sname in enumerate(SCEN):
    rr = r5 + 2 + i
    put(ws, rr, 1, sname, F_BB if sname in ("Base", "Bull", "Bear") else F_B)
    for j, t in enumerate(OUTY):
        f = "=" + "+".join(f"({seg_sum(sname, ORGSEGS[o], 'total', t)})*{PAY[o]}" for o in ORG)
        put(ws, rr, 2 + j, f, F_BB if sname == "Base" else F_B, NUM, FILL_TOT if sname == "Base" else None)
    put(ws, rr, 8, f"=G{rr}/G{6 + i}", F_B, PCT1)
put(ws, r5 + 3 + len(SCEN), 1, "- " + inp["payable_note"], F_SUB)
r4 = r5 + 5 + len(SCEN)
put(ws, r4, 1, "How to read", F_SEC)
notes = [
    "TAM = every test Medicare's final LCD (L40060/L40058) would cover if every eligible recipient were tested on schedule. It is a ceiling, not a forecast of tests actually run.",
    "Volumes are calendar-year tests: post-transplant-year caps are spread across calendar years (Scenarios: f1).",
    "Coverage scenarios start in 2027 (first full year after the LCD took effect 2026-08-30); transplant-flow scenarios start in 2026.",
    "Excluded: liver (no LCD surveillance limit found), surveillance in grafts older than 5 years, for-cause in heart/lung grafts older than 10 years, pre-transplant and oncology (NavDx) testing (oncology has its own workbook).",
    "Revised 2026-12-18 after a source-checked assumption review: for-cause recalibrated, kidney/lung years 4-5 at 1/yr, kidney 10-yr survival lowered, heart-lung counted once, payable view added.",
    "Every input traces to the Sources sheet (S#) or the Assumptions sheet (A#).",
]
for i, n in enumerate(notes):
    put(ws, r4 + 1 + i, 1, f"- {n}", F_B)
ws.column_dimensions["A"].width = 46
for c in "BCDEFGHI":
    ws.column_dimensions[c].width = 13

# ======================= Sources & Assumptions =======================
ws_s = sheet(wb, "Sources")
title(ws_s, "Sources", "Retrieved 2026-12-17. 'Local' names the author's saved copy; those copies are not redistributed, use the URLs.")
header(ws_s, 4, 1, ["ID", "What it supports", "URL / identifier", "Local copy"])
for i, (sid, s) in enumerate(inp["sources"].items()):
    rr = 5 + i
    put(ws_s, rr, 1, sid, F_BB)
    put(ws_s, rr, 2, s["title"], F_B, align="left")
    put(ws_s, rr, 3, s["url"], F_B, align="left")
    put(ws_s, rr, 4, s["local"], F_B, align="left")
    ws_s.row_dimensions[rr].height = 60
ws_s.column_dimensions["A"].width = 6
ws_s.column_dimensions["B"].width = 80
ws_s.column_dimensions["C"].width = 50
ws_s.column_dimensions["D"].width = 40
rr = 6 + len(inp["sources"])
put(ws_s, rr, 1, "Digitized values", F_SEC)
put(ws_s, rr + 1, 1, "Where SRTR gives a series only as a chart (Figures OV 5, OV 6, KI 39), values were read by locating marker centroids in the published PNG "
    "(data in transplant/data/digitized_*.json). Against the counts SRTR states in its text (2013, 2023, 2024), "
    "the reads differ by at most 0.2% (kidney 28,488 vs 28,492; heart 4,600 vs 4,599; lung 1,942 vs 1,947). Text values replace reads wherever they exist.",
    F_B, align="left")
ws_s.merge_cells(start_row=rr + 1, start_column=1, end_row=rr + 1, end_column=4)
ws_s.row_dimensions[rr + 1].height = 48

ws_a = sheet(wb, "Assumptions")
title(ws_a, "Assumptions (analyst judgement, not sourced facts)", "Each is varied by at least one scenario or stated as a limitation.")
header(ws_a, 4, 1, ["ID", "Assumption", "Value", "Why", "Varied in"])
A = [
    ("A1", "Surveillance in post-transplant years 4-5", "Heart 2 per year; kidney and lung 1 per year",
     "The LCD sets no numeric cap after year 3 (frequency 'according to the clinical validity and utility of the analyte'). Heart has late-graft evidence (SHORE: 2,240 patients, median 48.8 months follow-up); kidney and lung registries stop at 3 years (KOAR, ADMIRAL) or 1 year (ALAMO), so 1/yr (range 0-2). See docs/transplant_tam.md.",
     "Coverage contraction (0), Coverage expansion (2, plus years 6-10)"),
    ("A2", "Surveillance in years 6-10 under coverage expansion", "1 per year",
     "Requires a test to meet the S9 criteria for >5-year surveillance; annual testing is the minimum useful schedule.", "Bull, Coverage expansion"),
    ("A3", "For-cause tests per recipient", "Kidney 1.75 / 0.875 / 0.875 in yrs 1-3, 0.25 in yrs 4-10; heart 0.491 then 0.246; lung 0.289 then 0.145",
     "No for-cause frequency limit in the LCD (S8). Kidney calibrated to CareDx's observed mix (S16): ~7 tests per patient in years 1-3 and ~50% for-cause gives 3.5 for-cause tests, split 2:1:1; 0.25/yr later is judgement. Heart and lung: 2.9 for-cause work-ups per confirmed rejection (ProActive 254/88, S17) x SRTR 1-yr rejection. The old model (2x rejection) gave only 3% of the TAM.",
     "Bull x1.5, Bear x0.5"),
    ("A4", "Share of year-1 tests in the transplant's calendar year", "0.6",
     "Year-1 protocols are front-loaded (S12). Changes timing only, not the total per recipient.", "Not varied"),
    ("A5", "Graft-age window; older kidney grafts", "10 years; plus 0.075 for-cause tests/yr on kidney grafts older than 10 years",
     "Surveillance coverage ends by year 5 (S9). For-cause is the only Medicare route in older grafts; Trifecta-Kidney biopsies spanned up to 32 years. Older stock = USRDS 273,041 minus the model's 0-9 stock (Survival sheet), held flat. Rate is judgement (research range 0.05-0.10).", "For-cause multiplier"),
    ("A6", "Coverage scenarios start", "2027",
     "First full year after the final LCD took effect on 2026-08-30 (S11).", "All coverage scenarios"),
    ("A7", "Coverage contraction design", "Draft LCD 2/yr in years 2-3, none after year 3",
     "The July 2025 draft (S10) said 2 per year after year 1; the final raised it to 4. A reversal is the clearest downside path.", "Bear, Coverage contraction"),
    ("A8", "Transplant growth cases", "Base = half the 2019-24 CAGR; up = full CAGR; down = kidney -1%/yr, heart and lung flat",
     "2024-25 flows stalled (kidney -0.4% in 2025, deceased donors -2.5%, S7) while IOTA and the OPO rule push the other way.", "Supply up/down, Bull, Bear"),
    ("A9", "Heart/lung survival", "Patient survival used for graft survival",
     "SRTR reports patient, not graft, survival for adult heart and lung; retransplants are a small share, so graft survival is slightly lower and the TAM slightly overstated.", "Limitation"),
    ("A10", "Kidney 10-year graft survival", "DD 55.3%, LD 69.7% (log-linear 5 -> 10 yrs)",
     "Poggio 2021 (S15): median graft survival 11.7 yrs DD and 19.2 yrs LD; constant hazard gives these 10-yr values (old model implied 58.6% / 75.2%). Heart and lung beyond 5 years continue the last segment's hazard.", "Limitation"),
    ("A11", "Heart-lung transplants", "Counted once, under heart",
     "SRTR heart and lung totals both include them (58 in 2024, S18); lung flows x (1 - 58/3,404) in every year.", "Not varied"),
    ("A12", "Payable view", "Kidney 60%, heart 90%, lung 30% of the ceiling",
     "CareDx's Medicare+commercial covered lives (S19) as a proxy for the category. Heart uses AlloMap's 90% because a draw is billable if either test is covered (AlloSure Heart alone 40%). Ignores the 36-month ESRD Medicare cut-off.", "Shown beside every scenario"),
]
for i, row in enumerate(A):
    rr = 5 + i
    for j, v in enumerate(row):
        put(ws_a, rr, 1 + j, v, F_BB if j == 0 else F_B, align="left")
    ws_a.row_dimensions[rr].height = 58
for c, w in zip("ABCDE", (6, 36, 30, 80, 30)):
    ws_a.column_dimensions[c].width = w

wb.save(OUT)
print("saved", OUT)

# ======================= recalc + check =======================
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", td, str(OUT)],
                   check=True, capture_output=True)
    rec = load_workbook(Path(td) / OUT.name, data_only=True)
    ws = rec["Summary"]
    worst = 0.0
    for i, sname in enumerate(SCEN):
        ref = tam_engine.run(inp, sname)
        for j, t in enumerate(OUTY):
            xl = ws.cell(row=6 + i, column=2 + j).value
            py = ref["total"][t]["total"]
            if xl is None:
                raise SystemExit(f"blank cell for {sname} {t}")
            worst = max(worst, abs(xl - py) / py)
        print(f"{sname:<26}" + "".join(f"{ws.cell(row=6 + i, column=2 + j).value:>10,.0f}" for j in range(len(OUTY))))
    errs = [(c.coordinate, c.value) for s in rec for row in s.iter_rows() for c in row
            if isinstance(c.value, str) and c.value.startswith(("#", "Err:"))]
    print("max relative diff workbook vs engine:", f"{worst:.2e}", "| error cells:", errs[:5])
