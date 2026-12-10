#!/usr/bin/env python3
"""PoC v4: two-component (hurdle / mixture) transfer model on the existing v3 runs.

No new simulation. Inputs: experiments/pilot_v3_3sim/analysis/{per_run.csv, per_node.csv}
(produced by analyze_poc_v3.py from the raw logs). Design: docs/mathematical_models.md §7.

Target: distribution and regime mean of the Cooja (high-fidelity reference simulator) run-level
network value (node mean) in a held-out regime (LORO).
"""
import csv
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.stats import wasserstein_distance, wilcoxon

sys.path.insert(0, os.path.dirname(__file__))
from analyze_poc import style_axes, logit, expit  # noqa: E402

WS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXP = os.path.join(WS, "experiments", "pilot_v3_3sim")
AN = os.path.join(EXP, "analysis")
OUT = os.path.join(AN, "v4")
FIG = os.path.join(WS, "docs", "figures")
SC = json.load(open(os.path.join(EXP, "scenario_v3.json")))
REGIMES = list(SC["regimes"])
RHO = {rg: SC["regimes"][rg]["rho"] for rg in REGIMES}
SOURCES = ["6tisch", "tschsim"]
METHODS = ["baseline", "6tisch", "tschsim"]
METRICS = ["pdr", "lat_s", "dc", "ctrl_rate"]
SCALE = {"pdr": 100.0, "dc": 100.0, "lat_s": 1.0, "ctrl_rate": 1.0}
UNIT = {"pdr": "pp", "dc": "pp", "lat_s": "s", "ctrl_rate": "/düğüm/dk"}
NAMES = {"pdr": "PDR", "lat_s": "Gecikme", "dc": "Görev döngüsü", "ctrl_rate": "Kontrol"}
TR = {"pdr": (lambda y: logit(np.clip(y, 1e-4, 1 - 1e-4)), expit),
      "dc": (lambda y: logit(np.clip(y, 1e-4, 1 - 1e-4)), expit),
      "lat_s": (lambda y: np.log(np.maximum(y, 1e-3)), np.exp),
      "ctrl_rate": (lambda y: np.log(np.maximum(y, 1e-3)), np.exp)}
LAM = 1.0
B = 300
NDRAW = 50
LABEL = {"baseline": "Simülatörsüz taban", "6tisch": "6TiSCH → Cooja", "tschsim": "TSCH-Sim → Cooja",
         "unimodal": "Tek modlu taban"}
COL = {"cooja": "#257de0", "6tisch": "#f47230", "tschsim": "#6a4ce2", "baseline": "#9a9a9a"}
INK, INK2 = "#1f1f1f", "#5c5c5c"


# ---------------------------------------------------------------- data
def load():
    runs = {}
    for r in csv.DictReader(open(os.path.join(AN, "per_run.csv"))):
        d = {k: float(r[k]) for k in ["rho_eff", "join_600", "pdr_net", "pdr", "lat_s", "dc", "ctrl_rate"]}
        d["drops"] = sum(json.loads(r["drops"]).values()) if r["drops"] else 0
        d["seed"] = int(r["seed"])
        runs.setdefault((r["sim"], r["regime"]), {})[d["seed"]] = d
    for r in csv.DictReader(open(os.path.join(AN, "per_node.csv"))):
        d = runs[(r["sim"], r["regime"])][int(r["seed"])]
        d.setdefault("_ntx", 0.0)
        d["_ntx"] += float(r["n_tx"])
        for k in ("retx", "hop"):
            v = float(r[k]) if r[k] not in ("", "nan") else np.nan
            d.setdefault("_" + k, []).append(v)
    out = {}
    for key, by_seed in runs.items():
        L = []
        for s in sorted(by_seed):
            d = by_seed[s]
            d["retx"] = float(np.nanmean(d.pop("_retx"))) if "_retx" in d else np.nan
            d["hop"] = float(np.nanmean(d.pop("_hop"))) if "_hop" in d else np.nan
            ntx = d.pop("_ntx", 0.0)
            d["drop_rate"] = d["drops"] / ntx if ntx > 0 else 0.0
            L.append(d)
        out[key] = L
    return out


def mode_primary(d):
    return int(d["pdr_net"] < 0.95 or d["lat_s"] > 10.0)


def mode_dc(d):
    return int(d["dc"] > 0.03)


def mode_kmeans(R):
    """2-means on standardized transformed metrics of all Cooja runs; collapse = cluster with lower PDR."""
    rows = [(rg, i, d) for rg in REGIMES for i, d in enumerate(R[("cooja", rg)])]
    X = np.array([[TR[m][0](np.array(d[m])) for m in METRICS] for _, _, d in rows], float)
    X = (X - X.mean(0)) / X.std(0)
    rng = np.random.default_rng(0)
    best = None
    for _ in range(50):
        C = X[rng.choice(len(X), 2, replace=False)]
        for _ in range(100):
            lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), 1)
            if len(set(lab)) < 2:
                break
            C2 = np.array([X[lab == k].mean(0) for k in range(2)])
            if np.allclose(C, C2):
                break
            C = C2
        if len(set(lab)) < 2:
            continue
        sse = sum(((X[lab == k] - C[k]) ** 2).sum() for k in range(2))
        if best is None or sse < best[0]:
            best = (sse, lab.copy(), C.copy())
    lab, C = best[1], best[2]
    coll = int(np.argmin(C[:, 0]))      # lower PDR centroid
    return {(rg, i): int(lab[j] == coll) for j, (rg, i, _) in enumerate(rows)}


# ---------------------------------------------------------------- source index
FEATS = ["retx", "ctrl_rate", "rho_eff", "drop_rate", "hop", "src_collapse"]


def source_features(R, src):
    F = {}
    for rg in REGIMES:
        L = R[(src, rg)]
        F[rg] = {k: float(np.nanmean([d[k] for d in L])) for k in FEATS[:-1]}
        F[rg]["src_collapse"] = float(np.mean([mode_primary(d) for d in L]))
    return F


def index(R, method, feats=None):
    rho = np.array([RHO[rg] for rg in REGIMES])
    if method == "baseline":
        z = (rho - rho.mean()) / rho.std()
        return dict(zip(REGIMES, z)), None
    F = source_features(R, method)
    feats = feats or FEATS
    Z, used = [], {}
    for k in feats:
        v = np.array([F[rg][k] for rg in REGIMES])
        if not np.all(np.isfinite(v)) or v.std() < 1e-12:
            used[k] = "sabit/NaN — dışarıda"
            continue
        sgn = np.sign(np.corrcoef(v, rho)[0, 1]) or 1.0
        Z.append(sgn * (v - v.mean()) / v.std())
        used[k] = "+" if sgn > 0 else "−"
    c = np.mean(Z, 0)
    c = (c - c.mean()) / c.std()
    return dict(zip(REGIMES, c)), {"features": F, "sign": used}


# ---------------------------------------------------------------- model pieces
def fit_logistic(c, y, lam=LAM):
    c, y = np.asarray(c, float), np.asarray(y, float)

    def nll(w):
        eta = w[0] + w[1] * c
        return np.sum(np.logaddexp(0, eta) - y * eta) + 0.5 * lam * w[1] ** 2

    w = minimize(nll, np.zeros(2), method="BFGS").x
    return w


def fit_ridge1(c, z, lam=LAM):
    c, z = np.asarray(c, float), np.asarray(z, float)
    if len(z) < 3 or len(set(np.round(c, 9))) < 2:
        a = z.mean()
        return a, 0.0, z - a
    cm = c.mean()
    b = np.sum((c - cm) * (z - z.mean())) / (np.sum((c - cm) ** 2) + lam)
    a = z.mean() - b * cm
    return a, b, z - (a + b * c)


def predictive(train, c_of, c_new, metric, rng, mixture=True):
    """train: list of (regime, value_dict, mode). Returns samples (orig units), per-mode samples, p draws."""
    T, Ti = TR[metric]
    by_rg = {}
    for rg, d, k in train:
        by_rg.setdefault(rg, []).append((d, k))
    S, Sk, P = [], {0: [], 1: []}, []
    for _ in range(B):
        bt = []
        for rg, L in by_rg.items():
            for j in rng.integers(0, len(L), len(L)):
                bt.append((rg, L[j][0], L[j][1]))
        c = np.array([c_of[rg] for rg, _, _ in bt])
        z = T(np.array([d[metric] for _, d, _ in bt]))
        k = np.array([m for _, _, m in bt])
        if not mixture:
            a, b, res = fit_ridge1(c, z)
            S.append(Ti(a + b * c_new + rng.choice(res, NDRAW)))
            continue
        w = fit_logistic(c, k)
        p = expit(w[0] + w[1] * c_new)
        P.append(p)
        modes = rng.random(NDRAW) < p
        draw = np.empty(NDRAW)
        for mk in (0, 1):
            sel = k == mk
            if sel.sum() == 0:          # mode absent in this bootstrap: fall back to pooled fit
                a, b, res = fit_ridge1(c, z)
            else:
                a, b, res = fit_ridge1(c[sel], z[sel])
            ymk = Ti(a + b * c_new + rng.choice(res, NDRAW))
            Sk[mk].append(ymk)
            draw[modes == mk] = ymk[modes == mk]
        S.append(draw)
    return np.concatenate(S), {k: np.concatenate(v) if v else None for k, v in Sk.items()}, np.array(P)


def crps(samples, y):
    x = np.sort(samples)
    n = len(x)
    e1 = np.mean(np.abs(x - y))
    # E|X-X'| via sorted formula
    i = np.arange(1, n + 1)
    e2 = 2.0 * np.sum((2 * i - n - 1) * x) / (n * n)
    return e1 - 0.5 * e2


# ---------------------------------------------------------------- evaluation
def evaluate(R, modes, method, metric, mixture=True, feats=None, seed=0):
    rng = np.random.default_rng(seed)
    c_of, _ = index(R, "baseline" if method in ("baseline", "unimodal") else method, feats)
    coo = {rg: R[("cooja", rg)] for rg in REGIMES}
    res = {}
    for rg in REGIMES:
        train = [(g, d, modes[(g, i)]) for g in REGIMES if g != rg for i, d in enumerate(coo[g])]
        S, Sk, P = predictive(train, c_of, c_of[rg], metric, rng, mixture)
        obs = np.array([d[metric] for d in coo[rg]])
        k_obs = np.array([modes[(rg, i)] for i in range(len(obs))])
        lo, hi = np.quantile(S, [0.025, 0.975])
        r = {"obs": obs.tolist(), "obs_mode": k_obs.tolist(), "mean_pred": float(S.mean()),
             "mean_obs": float(obs.mean()), "se_obs": float(obs.std(ddof=1) / np.sqrt(len(obs))),
             "pi": [float(lo), float(hi)], "width": float(hi - lo),
             "cov": float(np.mean((obs >= lo) & (obs <= hi))),
             "crps": [float(crps(S, y)) for y in obs],
             "w1": float(wasserstein_distance(S, obs)),
             "q": np.quantile(S, [0.025, 0.25, 0.5, 0.75, 0.975]).tolist()}
        if mixture:
            p = float(P.mean())
            r.update({"p_pred": p, "p_obs": float(k_obs.mean()),
                      "brier": float(np.mean((P.mean() - k_obs) ** 2)),
                      "y_h": float(Sk[0].mean()), "y_c": float(Sk[1].mean()),
                      "mean_mix": float((1 - p) * Sk[0].mean() + p * Sk[1].mean())})
        res[rg] = r
    agg = {"mean_abs_err": float(np.mean([abs(res[g]["mean_pred"] - res[g]["mean_obs"]) for g in REGIMES])),
           "crps": float(np.mean([x for g in REGIMES for x in res[g]["crps"]])),
           "w1": float(np.mean([res[g]["w1"] for g in REGIMES])),
           "cov": float(np.mean([res[g]["cov"] for g in REGIMES])),
           "width": float(np.mean([res[g]["width"] for g in REGIMES])),
           "se_obs": float(np.mean([res[g]["se_obs"] for g in REGIMES]))}
    if mixture:
        agg["p_abs_err"] = float(np.mean([abs(res[g]["p_pred"] - res[g]["p_obs"]) for g in REGIMES]))
        agg["brier"] = float(np.mean([res[g]["brier"] for g in REGIMES]))
    return {"regimes": res, "agg": agg}


def paired(a_by_rg, b_by_rg, seed=0):
    """CRPS difference a-b per run; stratified bootstrap CI over regimes + Wilcoxon."""
    rng = np.random.default_rng(seed)
    D = {rg: np.array(a_by_rg[rg]) - np.array(b_by_rg[rg]) for rg in REGIMES}
    allD = np.concatenate([D[rg] for rg in REGIMES])
    boots = [np.mean(np.concatenate([rng.choice(D[rg], len(D[rg])) for rg in REGIMES])) for _ in range(5000)]
    try:
        p = float(wilcoxon(allD).pvalue)
    except ValueError:
        p = float("nan")
    return {"delta": float(allD.mean()), "ci95": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
            "wilcoxon_p": p}


# ---------------------------------------------------------------- figure
def fig7(R, E, modes, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig = plt.figure(figsize=(16, 8.6))
    gs = fig.add_gridspec(2, 4, hspace=0.5, wspace=0.32, height_ratios=[1.25, 1])
    xr = np.arange(len(REGIMES))
    off = {"baseline": -0.24, "6tisch": 0.0, "tschsim": 0.24}
    for j, m in enumerate(METRICS):
        ax = fig.add_subplot(gs[0, j])
        style_axes(ax)
        sc = SCALE[m]
        for i, rg in enumerate(REGIMES):
            for s in METHODS:
                r = E[m][s]["mix"]["regimes"][rg]
                q = np.array(r["q"]) * sc
                x = i + off[s]
                ax.plot([x, x], [q[0], q[4]], color=COL[s], lw=2, solid_capstyle="round")
                ax.plot([x, x], [q[1], q[3]], color=COL[s], lw=6, alpha=0.45, solid_capstyle="butt")
                ax.plot(x, r["mean_pred"] * sc, "D", color=COL[s], ms=5, mec="white", mew=0.8, zorder=4)
            obs = np.array(R[("cooja", rg)] and [d[m] for d in R[("cooja", rg)]]) * sc
            km = np.array([modes[(rg, k)] for k in range(len(obs))])
            jit = np.linspace(-0.08, 0.08, len(obs)) + i + 0.40
            ax.scatter(jit[km == 0], obs[km == 0], s=16, color=COL["cooja"], zorder=5, lw=0)
            ax.scatter(jit[km == 1], obs[km == 1], s=16, facecolor="white", edgecolor=COL["cooja"], lw=1.1, zorder=5)
            ax.plot([i + 0.32, i + 0.48], [obs.mean()] * 2, color=INK, lw=1.2, zorder=6)
        if m in ("pdr", "dc"):
            ax.set_ylim(0, 100)
        else:
            ax.set_ylim(bottom=0)
        ax.set_xticks(xr + 0.08)
        ax.set_xticklabels(["%s\nρ=%.2f" % (rg.split("_")[0], RHO[rg]) for rg in REGIMES], fontsize=7.5, color=INK)
        ax.set_title("%s [%s] — LORO karışım öngörüsü" % (NAMES[m], UNIT[m] if m not in ("pdr", "dc") else "%"),
                     fontsize=9, color=INK, loc="left")
    # p_collapse
    ax = fig.add_subplot(gs[1, 0])
    style_axes(ax)
    pobs = [E["pdr"]["baseline"]["mix"]["regimes"][rg]["p_obs"] for rg in REGIMES]
    ax.bar(xr, pobs, 0.6, color=COL["cooja"], alpha=0.25, edgecolor="white", label="Cooja gözlenen oran")
    for s in METHODS:
        ax.plot(xr, [E["pdr"][s]["mix"]["regimes"][rg]["p_pred"] for rg in REGIMES], "-o", color=COL[s], lw=2,
                ms=6, mec="white", mew=1)
    ax.set_ylim(0, 1.05)
    ax.set_xticks(xr)
    ax.set_xticklabels([rg.split("_")[0] for rg in REGIMES], fontsize=8, color=INK)
    ax.text(0, 1.0, "açık mavi çubuk = Cooja gözlenen oran", fontsize=6.8, color=INK2, ha="left")
    ax.set_title("Bileşen 1: p_collapse (LORO)", fontsize=9, color=INK, loc="left")
    # CRPS skill
    ax = fig.add_subplot(gs[1, 1])
    style_axes(ax)
    w = 0.36
    for k, s in enumerate(SOURCES):
        v = [100 * (1 - E[m][s]["mix"]["agg"]["crps"] / E[m]["baseline"]["mix"]["agg"]["crps"]) for m in METRICS]
        xs = np.arange(4) + (k - 0.5) * (w + 0.02)
        ax.bar(xs, v, w, color=COL[s], edgecolor="white", linewidth=1.2)
        for x_, v_ in zip(xs, v):
            ax.text(x_, v_ + (0.6 if v_ >= 0 else -0.6), "%+.0f" % v_, ha="center",
                    va="bottom" if v_ >= 0 else "top", fontsize=7, color=INK)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(np.arange(4))
    ax.set_xticklabels(["PDR", "Gecikme", "Görev\ndöngüsü", "Kontrol"], fontsize=7.5, color=INK)
    ax.set_title("CRPS kazancı vs simülatörsüz taban [%]", fontsize=9, color=INK, loc="left")
    lim = max(abs(v) for v in ax.get_ylim())
    ax.set_ylim(-lim * 1.25, lim * 1.25)
    # PI width relative to the unimodal baseline, coverage on top
    ax = fig.add_subplot(gs[1, 2:])
    style_axes(ax)
    order = ["unimodal"] + METHODS
    w = 0.2
    for k, s in enumerate(order):
        xs = np.arange(4) + (k - 1.5) * (w + 0.015)
        for x_, m in zip(xs, METRICS):
            a = E[m]["baseline"]["uni"]["agg"] if s == "unimodal" else E[m][s]["mix"]["agg"]
            ref = E[m]["baseline"]["uni"]["agg"]["width"]
            v = 100 * a["width"] / ref
            ax.bar(x_, v, w, color="#d9d9d9" if s == "unimodal" else COL[s], edgecolor="white", linewidth=1.2)
            ax.text(x_, v + 2, "%d%%" % round(100 * a["cov"]), ha="center", va="bottom", fontsize=6.5, color=INK)
    ax.set_xticks(np.arange(4))
    ax.set_xticklabels(["%s\n(tek modlu: %.3g %s)" % (NAMES[m], E[m]["baseline"]["uni"]["agg"]["width"] * SCALE[m],
                        UNIT[m]) for m in METRICS], fontsize=7.5, color=INK)
    ax.set_ylim(0, 140)
    ax.set_ylabel("PI genişliği, tek modlu taban = 100", fontsize=8, color=INK2)
    ax.set_title("LORO %95 PI genişliği (çubuk) ve kapsaması (etiket)", fontsize=9, color=INK, loc="left")
    h = [Line2D([], [], color=COL[s], lw=6, alpha=0.8, label=LABEL[s]) for s in METHODS]
    h += [Line2D([], [], color="#d9d9d9", lw=6, label=LABEL["unimodal"]),
          Line2D([], [], ls="", marker="o", color=COL["cooja"], label="Cooja koşusu — sağlıklı mod"),
          Line2D([], [], ls="", marker="o", mfc="white", mec=COL["cooja"], label="Cooja koşusu — çöküş modu"),
          Line2D([], [], color=INK, lw=1.2, label="Cooja rejim ortalaması")]
    fig.legend(handles=h, loc="upper center", ncol=4, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.01))
    fig.text(0.01, 0.005, "Üst satır: ince çizgi = %95 PI, kalın = %50 PI, ◆ = öngörülen rejim ortalaması "
             "(1−p̂)ŷ_h + p̂ŷ_c. Mod tanımı: PDR_net < %95 veya gecikme > 10 s. Cooja = high-fidelity reference "
             "simulator. docs/mathematical_models.md §7", fontsize=7, color=INK2)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    R = load()
    modes = {(rg, i): mode_primary(d) for rg in REGIMES for i, d in enumerate(R[("cooja", rg)])}
    E = {}
    for m in METRICS:
        E[m] = {s: {"mix": evaluate(R, modes, s, m)} for s in METHODS}
        E[m]["baseline"]["uni"] = evaluate(R, modes, "unimodal", m, mixture=False)
    tests = {m: {s: {"crps": paired({rg: E[m][s]["mix"]["regimes"][rg]["crps"] for rg in REGIMES},
                                    {rg: E[m]["baseline"]["mix"]["regimes"][rg]["crps"] for rg in REGIMES}),
                     "crps_vs_unimodal": paired({rg: E[m][s]["mix"]["regimes"][rg]["crps"] for rg in REGIMES},
                                                {rg: E[m]["baseline"]["uni"]["regimes"][rg]["crps"] for rg in REGIMES})}
                 for s in METHODS} for m in METRICS}
    # sensitivity: alternative mode labels and retx-only index (aggregate CRPS only)
    sens = {}
    alt = {"dc>3%": {(rg, i): mode_dc(d) for rg in REGIMES for i, d in enumerate(R[("cooja", rg)])},
           "2-means": mode_kmeans(R)}
    for name, md in alt.items():
        sens[name] = {"p_obs": {rg: float(np.mean([md[(rg, i)] for i in range(10)])) for rg in REGIMES},
                      "crps": {m: {s: evaluate(R, md, s, m)["agg"]["crps"] for s in METHODS} for m in METRICS}}
    sens["retx-only index"] = {"crps": {m: {s: evaluate(R, modes, s, m, feats=["retx"])["agg"]["crps"]
                                            for s in METHODS} for m in METRICS}}
    idx = {s: index(R, s) for s in METHODS}
    src_modes = {s: {rg: float(np.mean([mode_primary(d) for d in R[(s, rg)]])) for rg in REGIMES} for s in SOURCES}
    summary = {"E": E, "tests": tests, "sens": sens,
               "index": {s: {"c": idx[s][0], "info": idx[s][1]} for s in METHODS},
               "src_collapse": src_modes,
               "p_obs": {rg: float(np.mean([modes[(rg, i)] for i in range(10)])) for rg in REGIMES}}
    json.dump(summary, open(os.path.join(OUT, "summary_v4.json"), "w"), indent=1)
    fig7(R, E, modes, os.path.join(FIG, "fig7_v4_bimodal_calibration.png"))
    write_tables(summary)
    print(open(os.path.join(OUT, "tables_v4.md")).read())


def f(v, m, d=2):
    return ("%.*f" % (d, v * SCALE[m]))


def write_tables(S):
    E, T = S["E"], S["tests"]
    L = ["### Tablo V4-1 — Mod yapısı (birincil tanım: PDR_net < %95 veya gecikme > 10 s)", "",
         "| Rejim | ρ | Cooja çöküş oranı | 6TiSCH çöküş oranı | TSCH-Sim çöküş oranı | c (6TiSCH) | c (TSCH-Sim) | c (taban = ρ z) |",
         "|---|---|---|---|---|---|---|---|"]
    for rg in REGIMES:
        L.append("| %s | %.3f | %d/10 | %d/10 | %d/10 | %+.2f | %+.2f | %+.2f |" % (
            rg, RHO[rg], round(10 * S["p_obs"][rg]), round(10 * S["src_collapse"]["6tisch"][rg]),
            round(10 * S["src_collapse"]["tschsim"][rg]), S["index"]["6tisch"]["c"][rg],
            S["index"]["tschsim"]["c"][rg], S["index"]["baseline"]["c"][rg]))
    L += ["", "### Tablo V4-2 — Bileşen 1: p_collapse, LORO", "",
          "| Yöntem | " + " | ".join("%s p̂ (gözlenen)" % rg.split("_")[0] for rg in REGIMES) + " | ort. |p̂−p| | Brier |",
          "|---|" + "---|" * (len(REGIMES) + 2)]
    for s in METHODS:
        r = E["pdr"][s]["mix"]
        L.append("| %s | %s | %.3f | %.3f |" % (LABEL[s], " | ".join(
            "%.2f (%.1f)" % (r["regimes"][rg]["p_pred"], r["regimes"][rg]["p_obs"]) for rg in REGIMES),
            r["agg"]["p_abs_err"], r["agg"]["brier"]))
    L += ["", "### Tablo V4-3 — V4 ana özet (LORO, 4 katlı; 40 Cooja koşusu)", "",
          "Δ CRPS = koşu başına CRPS(yöntem) − CRPS(simülatörsüz karışım tabanı); negatif = daha iyi. "
          "GA: rejim içinde tabakalı bootstrap; p: Wilcoxon.", "",
          "| Metrik | Yöntem | Rejim ort. MAE | Cooja ort. SE | CRPS | Δ CRPS vs taban [%95 GA] (p) | W1 | PI kapsama | PI genişliği |",
          "|---|---|---|---|---|---|---|---|---|"]
    for m in METRICS:
        a = E[m]["baseline"]["uni"]["agg"]
        L.append("| %s [%s] | %s | %s | %s | %s | — | %s | %d%% | %s |" % (
            NAMES[m], UNIT[m], LABEL["unimodal"] + " (karşılaştırma)", f(a["mean_abs_err"], m), f(a["se_obs"], m),
            f(a["crps"], m, 3), f(a["w1"], m), round(100 * a["cov"]), f(a["width"], m)))
        for s in METHODS:
            a = E[m][s]["mix"]["agg"]
            t = T[m][s]["crps"]
            dl = "— (referans)" if s == "baseline" else "%s [%s, %s] (%.2g)" % (
                f(t["delta"], m, 3), f(t["ci95"][0], m, 3), f(t["ci95"][1], m, 3), t["wilcoxon_p"])
            L.append("| %s [%s] | %s | %s | %s | %s | %s | %s | %d%% | %s |" % (
                NAMES[m], UNIT[m], "Karışım · " + LABEL[s], f(a["mean_abs_err"], m), f(a["se_obs"], m),
                f(a["crps"], m, 3), dl, f(a["w1"], m), round(100 * a["cov"]), f(a["width"], m)))
    L += ["", "### Tablo V4-4 — Rejime göre: öngörülen vs gözlenen rejim ortalaması ve %95 PI", "",
          "| Metrik | Yöntem | " + " | ".join("%s ŷ [PI] / Cooja ort." % rg.split("_")[0] for rg in REGIMES) + " |",
          "|---|---|" + "---|" * len(REGIMES)]
    for m in METRICS:
        for s in METHODS:
            r = E[m][s]["mix"]["regimes"]
            L.append("| %s | %s | %s |" % (NAMES[m], LABEL[s], " | ".join(
                "%s [%s, %s] / %s" % (f(r[rg]["mean_pred"], m, 1), f(r[rg]["pi"][0], m, 1), f(r[rg]["pi"][1], m, 1),
                                      f(r[rg]["mean_obs"], m, 1)) for rg in REGIMES)))
    L += ["", "### Tablo V4-5 — Karışım vs tek modlu taban (aynı ρ girdisi): Δ CRPS", "",
          "| Metrik | Yöntem | Δ CRPS vs tek modlu [%95 GA] (p) |", "|---|---|---|"]
    for m in METRICS:
        for s in METHODS:
            t = T[m][s]["crps_vs_unimodal"]
            L.append("| %s | Karışım · %s | %s [%s, %s] (%.2g) |" % (
                NAMES[m], LABEL[s], f(t["delta"], m, 3), f(t["ci95"][0], m, 3), f(t["ci95"][1], m, 3),
                t["wilcoxon_p"]))
    L += ["", "### Tablo V4-6 — Duyarlılık: ortalama CRPS (LORO)", "",
          "| Varyant | Metrik | Taban | 6TiSCH | TSCH-Sim |", "|---|---|---|---|---|"]
    for m in METRICS:
        L.append("| birincil | %s | %s | %s | %s |" % (NAMES[m], *[f(E[m][s]["mix"]["agg"]["crps"], m, 3)
                                                          for s in METHODS]))
    for name, v in S["sens"].items():
        for m in METRICS:
            L.append("| %s | %s | %s | %s | %s |" % (name, NAMES[m], *[f(v["crps"][m][s], m, 3) for s in METHODS]))
    for name in ("dc>3%", "2-means"):
        L.append("")
        L.append("Mod tanımı `%s` ile Cooja çöküş oranları: %s" % (name, ", ".join(
            "%s %.1f" % (rg.split("_")[0], S["sens"][name]["p_obs"][rg]) for rg in REGIMES)))
    L += ["", "### Tablo V4-7 — Kaynak öznitelikleri (rejim ortalaması) ve indeks işaretleri", "",
          "| Kaynak | Öznitelik | işaret | " + " | ".join(rg.split("_")[0] for rg in REGIMES) + " |",
          "|---|---|---|" + "---|" * len(REGIMES)]
    for s in SOURCES:
        info = S["index"][s]["info"]
        for k in FEATS:
            L.append("| %s | %s | %s | %s |" % (LABEL[s].split(" ")[0], k, info["sign"].get(k, ""),
                                               " | ".join("%.4g" % info["features"][rg][k] for rg in REGIMES)))
    open(os.path.join(OUT, "tables_v4.md"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
