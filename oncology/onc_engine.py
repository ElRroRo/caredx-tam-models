"""US HPV ctDNA (NavDx-type) testing TAM engine - test VOLUMES only, no dollars.

Tests_t = sum over indication i, cohort age k = 0..4 (5 post-treatment years):
          N_i[t-k] * E_i * S_i(k + 0.5) * Fcal_i(k)
        + D_i * N_i[t]                               (diagnostic / baseline test, expansion scenarios only)

  N_i     new HPV-attributable cases per year (CDC USCS 2018-2022 average, centred on 2020),
          grown by sex-specific annual rates.
  E_i     share entering post-treatment surveillance (curative intent, no evidence of disease).
  S_i     share alive and recurrence-free (log-linear between yearly anchors), at mid-year.
  Fcal_i  tests in calendar year k after the diagnosis year, from the MolDX schedule per
          post-treatment year F(j), shifted by the diagnosis-to-end-of-treatment lag (uniform
          diagnosis date within the year).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = list(range(2025, 2031))
ANCHOR = 2020
KMAX = 7  # calendar ages 0..6 (5 post-treatment years shifted by the lag spill into a 7th calendar year)


def load() -> dict:
    return json.loads((HERE / "onc_inputs.json").read_text())


def surv(anchors: list[float], age: float) -> float:
    """anchors[j-1] = share alive and recurrence-free at end of post-treatment year j."""
    pts = [(0.0, 1.0)] + [(float(j + 1), v) for j, v in enumerate(anchors)]
    for (x0, s0), (x1, s1) in zip(pts, pts[1:]):
        if age <= x1:
            return s0 * (s1 / s0) ** ((age - x0) / (x1 - x0))
    return pts[-1][1]


def calendar_weights(lag: float, nyears: int) -> list[list[float]]:
    """w[k][j] = share of post-treatment-year-(j+1) tests that fall in calendar year k after diagnosis.
    Diagnosis uniform on [0,1); post-treatment year j+1 covers [x+lag+j, x+lag+j+1); tests spread evenly."""
    steps = 2000
    w = [[0.0] * nyears for _ in range(KMAX)]
    for s in range(steps):
        x = (s + 0.5) / steps
        for j in range(nyears):
            a, b = x + lag + j, x + lag + j + 1
            for k in range(KMAX):
                lo, hi = max(a, k), min(b, k + 1)
                if hi > lo:
                    w[k][j] += (hi - lo) / steps
    return w


def tests_per_case_calendar(cad: list[float], surv_anchor: list[float], lag: float) -> list[float]:
    """Expected tests per new case (already filtered by E) in calendar year k after diagnosis,
    using survival at the mid-point of each post-treatment year."""
    n = len(cad)
    w = calendar_weights(lag, n)
    return [sum(w[k][j] * cad[j] * surv(surv_anchor, j + 0.5) for j in range(n)) for k in range(KMAX)]


def cases(inp: dict, scen: dict, ind: str) -> dict[int, float]:
    d = inp["indications"][ind]
    out = {}
    for y in range(ANCHOR - KMAX, YEARS[-1] + 1):
        tot = 0.0
        for sex, base in d["cases_2020"].items():
            g_hist = d["growth_hist"][sex]
            g_fwd = scen["growth"][ind][sex]
            if y <= 2025:
                tot += base * (1 + g_hist) ** (y - ANCHOR)
            else:
                tot += base * (1 + g_hist) ** (2025 - ANCHOR) * (1 + g_fwd) ** (y - 2025)
        out[y] = tot * scen.get("hpv_share_scale", {}).get(ind, 1.0)
    return out


def run(inp: dict, name: str) -> dict:
    scen = inp["scenarios"][name]
    lag = inp["dx_to_surveillance_lag_years"]
    res = {}
    for ind, d in inp["indications"].items():
        N = cases(inp, scen, ind)
        start = scen["covered_from"].get(ind)
        rows = {}
        for t in YEARS:
            cad = scen["cadence"][ind] if t >= inp["policy_start_year"] else inp["scenarios"]["Base"]["cadence"].get(ind)
            if start is None or t < start or cad is None:
                rows[t] = {"new_cases": N[t], "eligible_new": N[t] * d["eligible_share"], "surveillance": 0.0, "diagnostic": 0.0, "total": 0.0}
                continue
            tpc = tests_per_case_calendar(cad, d["surv_rfs"], lag)
            sv = sum(N[t - k] * d["eligible_share"] * tpc[k] for k in range(KMAX))
            dg_from = scen.get("diagnostic_from", {}).get(ind)
            dg = N[t] * scen.get("diagnostic_tests_per_case", 0.0) if dg_from and t >= dg_from else 0.0
            rows[t] = {"new_cases": N[t], "eligible_new": N[t] * d["eligible_share"], "surveillance": sv, "diagnostic": dg, "total": sv + dg}
        res[ind] = rows
    res["total"] = {t: {m: sum(res[i][t][m] for i in inp["indications"]) for m in res[next(iter(inp["indications"]))][t]} for t in YEARS}
    return res


if __name__ == "__main__":
    inp = load()
    print(f"{'':<28}" + "".join(f"{y:>10}" for y in YEARS))
    for name in inp["scenarios"]:
        r = run(inp, name)
        print(f"{name:<28}" + "".join(f"{r['total'][t]['total']:>10,.0f}" for t in YEARS))
    b = run(inp, "Base")
    for i in inp["indications"]:
        print(f"  {i:<14} 2025 {b[i][2025]['total']:>9,.0f}  2030 {b[i][2030]['total']:>9,.0f}  new cases 2025 {b[i][2025]['new_cases']:,.0f}")
