"""US transplant-rejection testing TAM engine (test volumes only, no dollars).

Tests_t = sum over segment s, graft age k = 0..K-1:
          N_s[t-k] * S_s(k + 0.5) * Fcal_o(k)

  N_s     annual US transplants (all ages) for segment s (kidney split living/deceased by
          donor share), projected 2026+ with the scenario growth rate.
  S_s     survival, log-linear between sourced anchors, at calendar mid-year.
  Fcal_o  tests in calendar year k after the transplant year, from the per-post-transplant-year
          cadence F(j): year 1 splits f1 / (1-f1) across calendar k=0 / k=1, later years 0.5/0.5.
          Surveillance and for-cause are computed separately and summed.

Reference implementation. build_tam_workbook.py writes the same arithmetic as live
Excel formulas and checks it against this module after a LibreOffice recalculation.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = list(range(2025, 2031))
SEGMENTS = [("kidney_dd", "kidney"), ("kidney_ld", "kidney"), ("heart", "heart"), ("lung", "lung")]


def load() -> dict:
    return json.loads((HERE / "tam_inputs.json").read_text())


def survival(anchors: dict, age: float) -> float:
    pts = [(0.0, 1.0)] + sorted((float(k), v) for k, v in anchors.items())
    for (x0, s0), (x1, s1) in zip(pts, pts[1:]):
        if age <= x1:
            return s0 * (s1 / s0) ** ((age - x0) / (x1 - x0))
    (x0, s0), (x1, s1) = pts[-2], pts[-1]
    return s1 * (s1 / s0) ** ((age - x1) / (x1 - x0))


def organ_flows(inp: dict, scen: dict, organ: str) -> dict[int, float]:
    n = {int(y): float(v) for y, v in inp["flows"][organ]["values"].items()}
    base_g = inp["scenarios"]["Base"]["flow_growth"][organ]["2026"]
    if 2025 not in n:  # heart, lung: 2025 unpublished -> Base growth in every scenario
        n[2025] = n[2024] * (1 + base_g)
    for y in range(2026, YEARS[-1] + 1):
        n[y] = n[y - 1] * (1 + scen["flow_growth"][organ][str(y)])
    if organ == "lung":  # heart-lung transplants counted once, under heart
        f = 1 - inp["heart_lung_overlap_2024"] / inp["flows"]["lung"]["values"]["2024"]
        n = {y: v * f for y, v in n.items()}
    return n


def ld_share(inp: dict, y: int) -> float:
    s = {int(k): v for k, v in inp["kidney_ld_share"]["values"].items()}
    return s[y] if y in s else s[max(s)]


def segment_flows(inp: dict, scen: dict) -> dict[str, dict[int, float]]:
    k = organ_flows(inp, scen, "kidney")
    return {
        "kidney_dd": {y: v * (1 - ld_share(inp, y)) for y, v in k.items()},
        "kidney_ld": {y: v * ld_share(inp, y) for y, v in k.items()},
        "heart": organ_flows(inp, scen, "heart"),
        "lung": organ_flows(inp, scen, "lung"),
    }


def calendar_cadence(per_year: list[float], f1: float, K: int) -> list[float]:
    """per_year[j-1] = tests in post-transplant year j. Returns tests in calendar k=0..K-1."""
    F = list(per_year) + [0.0] * (K + 1)
    out = []
    for k in range(K):
        if k == 0:
            out.append(f1 * F[0])
        elif k == 1:
            out.append((1 - f1) * F[0] + 0.5 * F[1])
        else:
            out.append(0.5 * F[k - 1] + 0.5 * F[k])
    return out


def cadences(inp: dict, scen: dict, organ: str) -> tuple[list[float], list[float]]:
    K, f1 = inp["max_graft_age"], inp["year1_calendar_share"]
    c = scen["cadence"][organ]
    fc_py = c["for_cause"][:K]
    # graft-age window: post-transplant years 1..K only
    return calendar_cadence(c["surveillance"][:K], f1, K), calendar_cadence(fc_py, f1, K)


def run(inp: dict, name: str) -> dict:
    scen = inp["scenarios"][name]
    K = inp["max_graft_age"]
    flows = segment_flows(inp, scen)
    out = {}
    for seg, organ in SEGMENTS:
        anchors = inp["survival"][seg if seg in inp["survival"] else organ]["anchors"]
        rows = {}
        for t in YEARS:
            cad_scen = scen if t >= inp["policy_start_year"] else inp["scenarios"]["Base"]
            sv, fc = cadences(inp, cad_scen, organ)
            s_tot = f_tot = alive_lt5 = 0.0
            for k in range(K):
                alive = flows[seg][t - k] * survival(anchors, k + 0.5)
                s_tot += alive * sv[k]
                f_tot += alive * fc[k]
                if k < 5:
                    alive_lt5 += alive
            rows[t] = {"transplants": flows[seg][t], "recipients_0_4": alive_lt5,
                       "surveillance": s_tot, "for_cause": f_tot, "total": s_tot + f_tot}
        out[seg] = rows
    # for-cause testing in kidney grafts older than the window (surveillance is not covered there)
    base_flows = segment_flows(inp, inp["scenarios"]["Base"])
    stock_in_window_2023 = sum(base_flows[seg][2023 - k] * survival(inp["survival"][seg]["anchors"], k + 0.5)
                               for seg in ("kidney_dd", "kidney_ld") for k in range(K))
    old_stock = inp["check_values"]["usrds_living_with_kidney_tx"] - stock_in_window_2023
    out["kidney_old"] = {}
    for t in YEARS:
        mult = scen["for_cause_multiplier"] if t >= inp["policy_start_year"] else 1.0
        fc = old_stock * inp["old_kidney_for_cause_rate"] * mult
        out["kidney_old"][t] = {"transplants": 0.0, "recipients_0_4": 0.0, "surveillance": 0.0, "for_cause": fc, "total": fc}
    out["kidney_old_stock"] = old_stock
    out["kidney"] = {t: {m: out["kidney_dd"][t][m] + out["kidney_ld"][t][m] + out["kidney_old"][t][m] for m in out["heart"][t]} for t in YEARS}
    out["total"] = {t: {m: sum(out[o][t][m] for o in ("kidney", "heart", "lung")) for m in out["heart"][t]} for t in YEARS}
    for t in YEARS:
        out["total"][t]["payable"] = sum(out[o][t]["total"] * inp["payable_share"][o] for o in ("kidney", "heart", "lung"))
    return out


if __name__ == "__main__":
    inp = load()
    for name in inp["scenarios"]:
        r = run(inp, name)
        print(f"{name:<26}" + "".join(f"{r['total'][t]['total']:>10,.0f}" for t in YEARS))
    b = run(inp, "Base")
    print("\nBase by organ, 2025 / 2030:")
    for o in ("kidney", "heart", "lung"):
        print(f"  {o:<7} {b[o][2025]['total']:>9,.0f} {b[o][2030]['total']:>9,.0f}  (surv {b[o][2025]['surveillance']:,.0f}, fc {b[o][2025]['for_cause']:,.0f})")
    print("  kidney recipients <5y old 2025:", f"{b['kidney'][2025]['recipients_0_4']:,.0f}")
    print("  kidney grafts older than window (2023):", f"{b['kidney_old_stock']:,.0f}", " old-graft for-cause 2025:", f"{b['kidney_old'][2025]['for_cause']:,.0f}")
    print("  Base payable 2025 / 2030:", f"{b['total'][2025]['payable']:,.0f} / {b['total'][2030]['payable']:,.0f}",
          " surveillance / for-cause 2025:", f"{b['total'][2025]['surveillance']:,.0f} / {b['total'][2025]['for_cause']:,.0f}")
