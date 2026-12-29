"""Reproduce the review summaries from the 130 coded approaches."""
import csv, json, math, statistics
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from scipy.stats import fisher_exact
from scipy.stats.contingency import odds_ratio as contingency_odds_ratio

DATA = Path(__file__).resolve().parent.parent / "data"


def pct(k, n):
    if n == 0:
        return 0
    return int(((Decimal(k) * Decimal(100)) / Decimal(n)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def fmt_p(p):
    if p < 0.0001:
        return "< 0.0001"
    if p < 0.01:
        return f"{p:.4f}"
    if p < 0.1:
        return f"{p:.3f}"
    return f"{p:.2f}"

def _fmt_or(val):
    if val is None or math.isnan(val):
        return "NA"
    if math.isinf(val):
        return "∞"
    return f"{val:.2f}"

def ftest(a1, n_a, b1, n_b):
    table = [[a1, n_a - a1], [b1, n_b - b1]]
    _, p = fisher_exact(table, alternative="two-sided")
    or_res = contingency_odds_ratio(table, kind="conditional")
    or_val = float(or_res.statistic)
    ci = or_res.confidence_interval(confidence_level=0.95)
    ci_lo, ci_hi = float(ci.low), float(ci.high)
    or_json = None if (math.isnan(or_val) or math.isinf(or_val)) else round(or_val, 3)
    ci_lo_json = None if (math.isnan(ci_lo) or math.isinf(ci_lo)) else round(ci_lo, 2)
    ci_hi_json = None if (math.isnan(ci_hi) or math.isinf(ci_hi)) else round(ci_hi, 2)
    return {
        "a": f"{a1}/{n_a}",
        "a_k": a1,
        "a_n": n_a,
        "a_pct": pct(a1, n_a),
        "b": f"{b1}/{n_b}",
        "b_k": b1,
        "b_n": n_b,
        "b_pct": pct(b1, n_b),
        "diff_pp": pct(a1, n_a) - pct(b1, n_b),
        "odds_ratio": or_json,
        "or_str": _fmt_or(or_val),
        "or_ci95": [ci_lo_json, ci_hi_json],
        "or_ci95_str": f"{_fmt_or(ci_lo)}–{_fmt_or(ci_hi)}",
        "p": float(p),
        "p_str": fmt_p(p),
    }

def wilson(k, n, z=1.959963984540054):
    """Wilson score 95% CI, returned as rounded integer percentages."""
    if n == 0:
        return [0, 0]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return [pct(int(round((centre - half) * 10000)), 10000), pct(int(round((centre + half) * 10000)), 10000)]

INFRASTRUCTURE_IDS = {"M099", "M100"}  # SpatialData, SpatialVista

EMPIRICAL_BENCHMARKS_16 = {
    "M001": "SABench (2026); Yao (2026); Hu (2024)",
    "M002": "SABench (2026); Yao (2026); Hu (2024)",
    "M008": "Yao (2026); Dong (2025)",
    "M017": "SABench (2026); Yao (2026); Dong (2025)",
    "M018": "SABench (2026); Yao (2026)",
    "M019": "SABench (2026)",
    "M020": "SABench (2026); Yao (2026); Hu (2024)",
    "M021": "SABench (2026); Yao (2026)",
    "M023": "SABench (2026); Yao (2026); Hu (2024)",
    "M027": "Yao (2026)",
    "M028": "Yao (2026)",
    "M032": "SABench (2026); Yao (2026)",
    "M034": "SABench (2026); Yao (2026)",
    "M036": "SABench (2026); Yao (2026); Hu (2024)",
    "M038": "Yao (2026)",
    "M089": "Yao (2026)",
}

def run_period_cmh(rows, year_key="Year"):
    """Compute period comparison (pre-2026 vs 2026), cohort-stratified OR, CMH test (uncorrected & continuity-corrected), Breslow–Day & composition shift."""
    from statsmodels.stats.contingency_tables import StratifiedTable

    c1 = [r for r in rows if r["Self_Aligning"] == "Yes"]
    c2 = [r for r in rows if r["Self_Aligning"] == "No"]
    ka = lambda rs: sum(1 for r in rs if r["Eval_Truth"] == "Known answer")
    pre = lambda rs: [r for r in rs if r[year_key] < 2026]
    y26 = lambda rs: [r for r in rs if r[year_key] == 2026]

    def odds(a, na, b, nb):
        return round((a * (nb - b)) / max((na - a) * b, 1e-9), 2)

    tables = []
    period = {}
    for lbl, rs in [("pooled", rows), ("cohort_I", c1), ("cohort_II", c2)]:
        a, na, b, nb = ka(y26(rs)), len(y26(rs)), ka(pre(rs)), len(pre(rs))
        ft = ftest(a, na, b, nb)
        period[lbl] = {
            "2026": f"{a}/{na}",
            "2026_pct": pct(a, na),
            "pre2026": f"{b}/{nb}",
            "pre2026_pct": pct(b, nb),
            "diff_pp": pct(a, na) - pct(b, nb),
            "odds_ratio": odds(a, na, b, nb),
            "or_ci95_str": ft["or_ci95_str"],
            "fisher_p": ft["p"],
            "fisher_p_str": ft["p_str"],
        }
        if lbl != "pooled":
            tables.append([[a, na - a], [b, nb - b]])
    st = StratifiedTable(tables)
    lo, hi = st.oddsratio_pooled_confint()
    cmh_p = float(st.test_null_odds(correction=False).pvalue)
    cmh_p_cc = float(st.test_null_odds(correction=True).pvalue)
    bd_p = float(st.test_equal_odds().pvalue)
    period["cmh_cohort_adjusted"] = {
        "common_odds_ratio": round(float(st.oddsratio_pooled), 2),
        "ci95": [round(float(lo), 2), round(float(hi), 2)],
        "ci95_str": f"{lo:.2f}–{hi:.2f}",
        "p": cmh_p,
        "p_str": fmt_p(cmh_p),
        "p_cc": cmh_p_cc,
        "p_cc_str": fmt_p(cmh_p_cc),
        "breslow_day_homogeneity_p": bd_p,
        "breslow_day_p_str": fmt_p(bd_p),
    }
    s_pre = len(pre(c2)) / max(len(pre(rows)), 1)
    s_26 = len(y26(c2)) / max(len(y26(rows)), 1)
    r1 = ka(pre(c1)) / max(len(pre(c1)), 1)
    r2 = ka(pre(c2)) / max(len(pre(c2)), 1)
    period["composition_shift"] = {
        "cohort_II_share_pre2026_pct": pct(len(pre(c2)), len(pre(rows))),
        "cohort_II_share_2026_pct": pct(len(y26(c2)), len(y26(rows))),
        "attributable_pp": round((s_26 - s_pre) * (r2 - r1) * 100, 1),
    }
    return period

def compute_stats(unified, ev_rows=None):
    """Compute exact uniform 130/130 statistics, BH FDR (m=13 primary & m=27 all-table) + Holm (FWER),
    Wilson 95% CIs, Mantel–Haenszel (uncorrected & continuity-corrected) + Breslow–Day, J/C vs Preprint
    OR reversal, evaluated-only DLPFC strata, 3D breakdown, empirical benchmark coverage & 4 sensitivities."""
    from statsmodels.stats.multitest import multipletests

    c1_all = [r for r in unified if r["Self_Aligning"] == "Yes"]
    c2_all = [r for r in unified if r["Self_Aligning"] == "No"]
    pr_all = [r for r in unified if r["Pub_Status"] != "Preprint"]
    pp_all = [r for r in unified if r["Pub_Status"] == "Preprint"]
    c1_pr = [r for r in c1_all if r["Pub_Status"] != "Preprint"]
    c2_pr = [r for r in c2_all if r["Pub_Status"] != "Preprint"]
    c1_pp = [r for r in c1_all if r["Pub_Status"] == "Preprint"]
    c2_pp = [r for r in c2_all if r["Pub_Status"] == "Preprint"]

    c1_26 = [r for r in c1_all if r["Year"] == 2026]
    c1_pre = [r for r in c1_all if r["Year"] < 2026]
    c1_pr_26 = [r for r in c1_pr if r["Year"] == 2026]
    c1_pr_pre = [r for r in c1_pr if r["Year"] < 2026]
    c1_dl = [r for r in c1_all if r["DLPFC"] == "Yes"]
    c1_nd = [r for r in c1_all if r["DLPFC"] != "Yes"]
    c1_pr_dl = [r for r in c1_pr if r["DLPFC"] == "Yes"]
    c1_pr_nd = [r for r in c1_pr if r["DLPFC"] != "Yes"]

    # Exact Table 1 per-row transform counts
    table1_transforms = {}
    for (task, coh) in sorted({(r["Primary_Task"], r["Cohort"]) for r in unified}):
        grp = [r for r in unified if (r["Primary_Task"], r["Cohort"]) == (task, coh)]
        table1_transforms[f"{task} | {coh}"] = dict(Counter(r["Transform"] for r in grp))

    # Exact 99/99 uniform Cohort I starting pose by all 7 principles
    pose_by_pr = {}
    for pr in sorted({r["Principle"] for r in c1_all}):
        sub = [r for r in c1_all if r["Principle"] == pr]
        pose_by_pr[pr] = {
            "n": len(sub),
            "needs_pre": sum(1 for r in sub if r["Starting_Pose"] == "Needs pre-align"),
            "insensitive": sum(1 for r in sub if r["Starting_Pose"] == "Insensitive"),
            "unclear": sum(1 for r in sub if r["Starting_Pose"] == "Unclear"),
        }

    # Exact clean-English dataset tallies over ALL 130 approaches (non-DLPFC Visium properly scoped!)
    def has_mouse_embryo(ds):
        toks = [t.strip().lower() for t in ds.split(";")]
        return any(("mosta" in t) or ("mouse embryo" in t) for t in toks)

    def has_visium_non_dlpfc(ds):
        toks = [t.strip().lower() for t in ds.split(";")]
        return any(("visium" in t) and ("dlpfc" not in t) for t in toks)

    def has_merfish(ds):
        return "merfish" in ds.lower() or "merscope" in ds.lower()

    def has_sim(ds):
        return "simulated" in ds.lower() or "synthetic" in ds.lower()

    def has_xenium(ds):
        return "xenium" in ds.lower()

    def has_starmap(ds):
        return "starmap" in ds.lower()

    def has_ccf(ds):
        return "ccf" in ds.lower() or "allen" in ds.lower()

    def has_drosophila(ds):
        return "drosophila" in ds.lower()

    def has_slideseq(ds):
        return "slide-seq" in ds.lower()

    ds_specs = [
        ("Mouse embryo (MOSTA / Stereo-seq / seqFISH)", has_mouse_embryo),
        ("MERFISH / MERSCOPE (mouse brain / organs)", has_merfish),
        ("Visium (non-DLPFC tissues)", has_visium_non_dlpfc),
        ("Simulated / synthetic datasets", has_sim),
        ("10x Xenium", has_xenium),
        ("STARmap / STARmap PLUS", has_starmap),
        ("Allen Brain CCF atlas", has_ccf),
        ("Drosophila embryo", has_drosophila),
        ("Slide-seq / Slide-seqV2", has_slideseq),
    ]
    datasets_130 = []
    for lbl, fn in ds_specs:
        n1 = sum(1 for r in c1_all if fn(r["Primary_Datasets"]))
        n2 = sum(1 for r in c2_all if fn(r["Primary_Datasets"]))
        datasets_130.append({"label": lbl, "total": n1 + n2, "pct": pct(n1 + n2, len(unified)), "c1": n1, "c2": n2})
    datasets_130.sort(key=lambda x: (-x["total"], x["label"]))

    stars_vals = [int(r["GitHub_Stars"]) for r in unified if str(r["GitHub_Stars"]).isdigit()]

    # Primary family of Fisher tests (full uniform 130 / 99 / 31)
    ka = lambda rs: sum(1 for r in rs if r["Eval_Truth"] == "Known answer")
    fisher_primary = {
        "c2_vs_c1_known_answer": ftest(ka(c2_all), len(c2_all), ka(c1_all), len(c1_all)),
        "c2_vs_c1_preprint": ftest(sum(1 for r in c2_all if r["Pub_Status"] == "Preprint"), len(c2_all), sum(1 for r in c1_all if r["Pub_Status"] == "Preprint"), len(c1_all)),
        "pooled_2026_vs_pre_known_answer": ftest(ka([r for r in unified if r["Year"] == 2026]), sum(1 for r in unified if r["Year"] == 2026), ka([r for r in unified if r["Year"] < 2026]), sum(1 for r in unified if r["Year"] < 2026)),
        "c1_2026_vs_pre_known_answer": ftest(ka(c1_26), len(c1_26), ka(c1_pre), len(c1_pre)),
        "c2_2026_vs_pre_known_answer": ftest(ka([r for r in c2_all if r["Year"] == 2026]), sum(1 for r in c2_all if r["Year"] == 2026), ka([r for r in c2_all if r["Year"] < 2026]), sum(1 for r in c2_all if r["Year"] < 2026)),
        "c1_2026_vs_pre_perturbation": ftest(sum(1 for r in c1_26 if r["Perturbation"] == "Yes"), len(c1_26), sum(1 for r in c1_pre if r["Perturbation"] == "Yes"), len(c1_pre)),
        "c1_2026_vs_pre_designed_rel": ftest(sum(1 for r in c1_26 if r["Designed_Reliability"] == "Yes"), len(c1_26), sum(1 for r in c1_pre if r["Designed_Reliability"] == "Yes"), len(c1_pre)),
        "c1_dlpfc_annot": ftest(sum(1 for r in c1_dl if r["Annot_Agreement"] == "Yes"), len(c1_dl), sum(1 for r in c1_nd if r["Annot_Agreement"] == "Yes"), len(c1_nd)),
        "c1_dlpfc_annot_only": ftest(sum(1 for r in c1_dl if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_dl), sum(1 for r in c1_nd if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_nd)),
        "c1_dlpfc_known_answer": ftest(ka(c1_dl), len(c1_dl), ka(c1_nd), len(c1_nd)),
        "c1_dlpfc_perturbation": ftest(sum(1 for r in c1_dl if r["Perturbation"] == "Yes"), len(c1_dl), sum(1 for r in c1_nd if r["Perturbation"] == "Yes"), len(c1_nd)),
        "pr_vs_pp_nocode": ftest(sum(1 for r in pr_all if r["Install"] in ("None found", "Empty repo")), len(pr_all), sum(1 for r in pp_all if r["Install"] in ("None found", "Empty repo")), len(pp_all)),
        "pr_vs_pp_pkg": ftest(sum(1 for r in pr_all if r["Install"] == "pip/conda"), len(pr_all), sum(1 for r in pp_all if r["Install"] == "pip/conda"), len(pp_all)),
    }

    # Sensitivity family of Fisher tests (14 tests: J/C strata, first-online year, excl. infra, excl. preprint-coded)
    c1_no_infra = [r for r in c1_all if r["Method_ID"] not in INFRASTRUCTURE_IDS]
    unified_no_infra = [r for r in unified if r["Method_ID"] not in INFRASTRUCTURE_IDS]
    c1_fo_26 = [r for r in c1_all if r["First_Online_Year"] == 2026]
    c1_fo_pre = [r for r in c1_all if r["First_Online_Year"] < 2026]
    u_fo_26 = [r for r in unified if r["First_Online_Year"] == 2026]
    u_fo_pre = [r for r in unified if r["First_Online_Year"] < 2026]
    pr_26 = [r for r in pr_all if r["Year"] == 2026]
    pr_pre = [r for r in pr_all if r["Year"] < 2026]

    preprint_coded_pr = [r for r in unified if r["Coded_From_Preprint"] == "Yes"]
    unified_no_pc = [r for r in unified if r["Coded_From_Preprint"] != "Yes"]
    c1_no_pc = [r for r in unified_no_pc if r["Self_Aligning"] == "Yes"]
    c2_no_pc = [r for r in unified_no_pc if r["Self_Aligning"] == "No"]
    c1_no_pc_dl = [r for r in c1_no_pc if r["DLPFC"] == "Yes"]
    c1_no_pc_nd = [r for r in c1_no_pc if r["DLPFC"] != "Yes"]

    fisher_sensitivity = {
        "pr_c2_vs_c1_known_answer": ftest(ka(c2_pr), len(c2_pr), ka(c1_pr), len(c1_pr)),
        "pr_pooled_2026_vs_pre_known_answer": ftest(ka(pr_26), len(pr_26), ka(pr_pre), len(pr_pre)),
        "pr_c1_2026_vs_pre_known_answer": ftest(ka(c1_pr_26), len(c1_pr_26), ka(c1_pr_pre), len(c1_pr_pre)),
        "pr_c1_2026_vs_pre_perturbation": ftest(sum(1 for r in c1_pr_26 if r["Perturbation"] == "Yes"), len(c1_pr_26), sum(1 for r in c1_pr_pre if r["Perturbation"] == "Yes"), len(c1_pr_pre)),
        "pr_c1_2026_vs_pre_designed_rel": ftest(sum(1 for r in c1_pr_26 if r["Designed_Reliability"] == "Yes"), len(c1_pr_26), sum(1 for r in c1_pr_pre if r["Designed_Reliability"] == "Yes"), len(c1_pr_pre)),
        "pr_c1_dlpfc_annot": ftest(sum(1 for r in c1_pr_dl if r["Annot_Agreement"] == "Yes"), len(c1_pr_dl), sum(1 for r in c1_pr_nd if r["Annot_Agreement"] == "Yes"), len(c1_pr_nd)),
        "pr_c1_dlpfc_annot_only": ftest(sum(1 for r in c1_pr_dl if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_pr_dl), sum(1 for r in c1_pr_nd if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_pr_nd)),
        "pr_c1_dlpfc_known_answer": ftest(ka(c1_pr_dl), len(c1_pr_dl), ka(c1_pr_nd), len(c1_pr_nd)),
        "pr_c1_dlpfc_perturbation": ftest(sum(1 for r in c1_pr_dl if r["Perturbation"] == "Yes"), len(c1_pr_dl), sum(1 for r in c1_pr_nd if r["Perturbation"] == "Yes"), len(c1_pr_nd)),
        "first_online_pooled_2026_vs_pre_known_answer": ftest(ka(u_fo_26), len(u_fo_26), ka(u_fo_pre), len(u_fo_pre)),
        "first_online_c1_2026_vs_pre_known_answer": ftest(ka(c1_fo_26), len(c1_fo_26), ka(c1_fo_pre), len(c1_fo_pre)),
        "no_infra_c2_vs_c1_known_answer": ftest(ka(c2_all), len(c2_all), ka(c1_no_infra), len(c1_no_infra)),
        "no_preprint_coded_c2_vs_c1_known_answer": ftest(ka(c2_no_pc), len(c2_no_pc), ka(c1_no_pc), len(c1_no_pc)),
        "no_preprint_coded_c1_dlpfc_annot_only": ftest(
            sum(1 for r in c1_no_pc_dl if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_no_pc_dl),
            sum(1 for r in c1_no_pc_nd if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(c1_no_pc_nd),
        ),
    }

    # Multiplicity adjustment: BH FDR + Holm-Bonferroni across primary family (m=13) AND full table (m=27)
    prim_keys = list(fisher_primary.keys())
    prim_ps = [fisher_primary[k]["p"] for k in prim_keys]
    prim_bh = multipletests(prim_ps, method="fdr_bh")[1]
    prim_holm = multipletests(prim_ps, method="holm")[1]
    for k, q, h in zip(prim_keys, prim_bh, prim_holm):
        fisher_primary[k]["q_bh"] = float(q)
        fisher_primary[k]["q_str"] = fmt_p(q)
        fisher_primary[k]["p_holm"] = float(h)
        fisher_primary[k]["holm_str"] = fmt_p(h)

    all_keys = [(fam, k) for fam, dct in (("fisher_primary", fisher_primary), ("fisher_sensitivity", fisher_sensitivity)) for k in dct]
    all_ps = [(fisher_primary if fam == "fisher_primary" else fisher_sensitivity)[k]["p"] for fam, k in all_keys]
    all_bh = multipletests(all_ps, method="fdr_bh")[1]
    all_holm = multipletests(all_ps, method="holm")[1]
    for (fam, k), q, h in zip(all_keys, all_bh, all_holm):
        tgt = fisher_primary if fam == "fisher_primary" else fisher_sensitivity
        tgt[k]["q_bh_all"] = float(q)
        tgt[k]["q_all_str"] = fmt_p(q)
        tgt[k]["p_holm_all"] = float(h)
        tgt[k]["holm_all_str"] = fmt_p(h)
        if fam == "fisher_sensitivity":
            tgt[k]["q_bh"] = float(q)
            tgt[k]["q_str"] = fmt_p(q)
            tgt[k]["p_holm"] = float(h)
            tgt[k]["holm_str"] = fmt_p(h)

    # Wilson 95% CIs for all uniform 130 / 98 / 32 headline proportions (keep legacy _99 keys as aliases)
    heads = {
        "c2_known_answer": (ka(c2_all), len(c2_all)),
        "c1_known_answer": (ka(c1_all), len(c1_all)),
        "c1_no_infra_known_answer": (ka(c1_no_infra), len(c1_no_infra)),
        "c1_pose_perturbation": (sum(1 for r in c1_all if r["Perturbation"] == "Yes"), len(c1_all)),
        "c2_slice_dropout": (sum(1 for r in c2_all if r["Perturbation"] == "Yes"), len(c2_all)),
        "dlpfc_130": (sum(1 for r in unified if r["DLPFC"] == "Yes"), len(unified)),
        "similar_structure_130": (sum(1 for r in unified if r["Similar_Structure"].startswith("Required")), len(unified)),
        "needs_prealign_c1": (sum(1 for r in c1_all if r["Starting_Pose"] == "Needs pre-align"), len(c1_all)),
        "needs_prealign_c1_99": (sum(1 for r in c1_all if r["Starting_Pose"] == "Needs pre-align"), len(c1_all)),
        "overlap_unstated_or_full_c1": (sum(1 for r in c1_all if r["Overlap"] in ("Not stated", "Full (assumed)")), len(c1_all)),
        "overlap_unstated_or_full_c1_99": (sum(1 for r in c1_all if r["Overlap"] in ("Not stated", "Full (assumed)")), len(c1_all)),
        "designed_rel_130": (sum(1 for r in unified if r["Designed_Reliability"] == "Yes"), len(unified)),
        "no_rel_130": (sum(1 for r in unified if r["Reliability"] == "None"), len(unified)),
        "no_rel_no_infra_128": (sum(1 for r in unified_no_infra if r["Reliability"] == "None"), len(unified_no_infra)),
    }
    wilson_ci95 = {k: {"k": a, "n": n, "pct": pct(a, n), "ci95": wilson(a, n)} for k, (a, n) in heads.items()}

    # Peer-reviewed sensitivity tallies for hidden assumptions (pr_all = 92, c1_pr = 77, c2_pr = 15)
    pr_assumptions = {
        "n_pr": len(pr_all),
        "n_c1_pr": len(c1_pr),
        "n_c2_pr": len(c2_pr),
        "similar_structure_req": sum(1 for r in pr_all if r["Similar_Structure"].startswith("Required")),
        "similar_structure_pct": pct(sum(1 for r in pr_all if r["Similar_Structure"].startswith("Required")), len(pr_all)),
        "needs_prealign": sum(1 for r in c1_pr if r["Starting_Pose"] == "Needs pre-align"),
        "needs_prealign_pct": pct(sum(1 for r in c1_pr if r["Starting_Pose"] == "Needs pre-align"), len(c1_pr)),
        "overlap_unstated_or_full": sum(1 for r in c1_pr if r["Overlap"] in ("Not stated", "Full (assumed)")),
        "overlap_unstated_or_full_pct": pct(sum(1 for r in c1_pr if r["Overlap"] in ("Not stated", "Full (assumed)")), len(c1_pr)),
        "designed_rel_pr": sum(1 for r in pr_all if r["Designed_Reliability"] == "Yes"),
        "designed_rel_pr_pct": pct(sum(1 for r in pr_all if r["Designed_Reliability"] == "Yes"), len(pr_all)),
        "c1_pr_known_answer": ka(c1_pr),
        "c1_pr_known_answer_pct": pct(ka(c1_pr), len(c1_pr)),
        "c2_pr_known_answer": ka(c2_pr),
        "c2_pr_known_answer_pct": pct(ka(c2_pr), len(c2_pr)),
    }

    # Sensitivity #3: Excluding infrastructure frameworks (SpatialData, SpatialVista)
    no_infra_summary = {
        "excluded_ids": sorted(INFRASTRUCTURE_IDS),
        "excluded_names": [r["Method"] for r in unified if r["Method_ID"] in INFRASTRUCTURE_IDS],
        "n_total": len(unified_no_infra),
        "n_c1": len(c1_no_infra),
        "c1_known_answer": f"{ka(c1_no_infra)}/{len(c1_no_infra)}",
        "c1_known_answer_pct": pct(ka(c1_no_infra), len(c1_no_infra)),
        "c1_surrogate_only": sum(1 for r in c1_no_infra if r["Eval_Truth"] == "Surrogate"),
        "c1_none_eval": sum(1 for r in c1_no_infra if r["Eval_Truth"] == "None"),
        "designed_rel": f"{sum(1 for r in unified_no_infra if r['Designed_Reliability'] == 'Yes')}/{len(unified_no_infra)}",
        "designed_rel_pct": pct(sum(1 for r in unified_no_infra if r["Designed_Reliability"] == "Yes"), len(unified_no_infra)),
        "no_rel": f"{sum(1 for r in unified_no_infra if r['Reliability'] == 'None')}/{len(unified_no_infra)}",
        "no_rel_pct": pct(sum(1 for r in unified_no_infra if r["Reliability"] == "None"), len(unified_no_infra)),
    }

    # Sensitivity #4: headline rates with vs without the peer-reviewed articles audited via open-access preprints
    def _headline(rows_all, rows_c1, rows_c2, rows_dl, rows_nd):
        def frac(k, n):
            return {"k": k, "n": n, "pct": pct(k, n), "str": f"{k}/{n}"}
        return {
            "n_total": len(rows_all),
            "n_c1": len(rows_c1),
            "n_c2": len(rows_c2),
            "c2_known_answer": frac(ka(rows_c2), len(rows_c2)),
            "c1_known_answer": frac(ka(rows_c1), len(rows_c1)),
            "c2_vs_c1_known_answer_p": ftest(ka(rows_c2), len(rows_c2), ka(rows_c1), len(rows_c1))["p_str"],
            "similar_structure_required": frac(sum(1 for r in rows_all if r["Similar_Structure"].startswith("Required")), len(rows_all)),
            "c1_needs_prealign": frac(sum(1 for r in rows_c1 if r["Starting_Pose"] == "Needs pre-align"), len(rows_c1)),
            "c1_overlap_unstated_or_full": frac(sum(1 for r in rows_c1 if r["Overlap"] in ("Not stated", "Full (assumed)")), len(rows_c1)),
            "no_reliability": frac(sum(1 for r in rows_all if r["Reliability"] == "None"), len(rows_all)),
            "designed_reliability": frac(sum(1 for r in rows_all if r["Designed_Reliability"] == "Yes"), len(rows_all)),
            "dlpfc": frac(sum(1 for r in rows_all if r["DLPFC"] == "Yes"), len(rows_all)),
            "c1_dlpfc_annot_only": ftest(
                sum(1 for r in rows_dl if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(rows_dl),
                sum(1 for r in rows_nd if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(rows_nd)),
        }

    preprint_coded_summary = {
        "n": len(preprint_coded_pr),
        "methods": [f"{r['Method_ID']} {r['Method']} ({r['Year']})" for r in preprint_coded_pr],
        "c1_n": sum(1 for r in preprint_coded_pr if r["Self_Aligning"] == "Yes"),
        "c2_n": sum(1 for r in preprint_coded_pr if r["Self_Aligning"] == "No"),
        "headline_all_130": _headline(unified, c1_all, c2_all, c1_dl, c1_nd),
        "headline_excluding_preprint_coded": _headline(unified_no_pc, c1_no_pc, c2_no_pc, c1_no_pc_dl, c1_no_pc_nd),
    }

    # Cohort II vs Cohort I known-answer stratified by publication status (exposes J/C vs Preprint OR contrast)
    preprint_reliant_n = sum(1 for r in unified if r["Pub_Status"] == "Preprint" or r["Coded_From_Preprint"] == "Yes")
    c2_vs_c1_by_pub = {
        "overall": ftest(ka(c2_all), len(c2_all), ka(c1_all), len(c1_all)),
        "jc": ftest(ka(c2_pr), len(c2_pr), ka(c1_pr), len(c1_pr)),
        "preprint": ftest(ka(c2_pp), len(c2_pp), ka(c1_pp), len(c1_pp)),
        "c2_jc_subcohorts": {
            "II-A": {"k": ka([r for r in c2_pr if r["Cohort"] == "II-A"]), "n": sum(1 for r in c2_pr if r["Cohort"] == "II-A")},
            "II-B": {"k": ka([r for r in c2_pr if r["Cohort"] == "II-B"]), "n": sum(1 for r in c2_pr if r["Cohort"] == "II-B")},
        },
        "c2_pp_subcohorts": {
            "II-A": {"k": ka([r for r in c2_pp if r["Cohort"] == "II-A"]), "n": sum(1 for r in c2_pp if r["Cohort"] == "II-A")},
            "II-B": {"k": ka([r for r in c2_pp if r["Cohort"] == "II-B"]), "n": sum(1 for r in c2_pp if r["Cohort"] == "II-B")},
        },
        "preprint_reliant_total": {"k": preprint_reliant_n, "n": len(unified), "pct": pct(preprint_reliant_n, len(unified))},
    }

    # Evaluated-only Cohort I and Cohort I-A DLPFC stratification (separating Eval_Truth == None from Surrogate)
    def _dlpfc_suite(subset):
        dl = [r for r in subset if r["DLPFC"] == "Yes"]
        nd = [r for r in subset if r["DLPFC"] != "Yes"]
        return {
            "n": len(subset),
            "n_dlpfc": len(dl),
            "n_non_dlpfc": len(nd),
            "known_answer": ftest(ka(dl), len(dl), ka(nd), len(nd)),
            "annot_agreement": ftest(sum(1 for r in dl if r["Annot_Agreement"] == "Yes"), len(dl), sum(1 for r in nd if r["Annot_Agreement"] == "Yes"), len(nd)),
            "annot_only": ftest(
                sum(1 for r in dl if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(dl),
                sum(1 for r in nd if r["Annot_Agreement"] == "Yes" and r["Eval_Truth"] != "Known answer"), len(nd),
            ),
            "perturbation": ftest(sum(1 for r in dl if r["Perturbation"] == "Yes"), len(dl), sum(1 for r in nd if r["Perturbation"] == "Yes"), len(nd)),
        }

    dlpfc_evaluated_only = {
        "c1_eval_only": _dlpfc_suite([r for r in c1_all if r["Eval_Truth"] != "None"]),
        "ia_all": _dlpfc_suite([r for r in c1_all if r["Cohort"] == "I-A"]),
        "ia_eval_only": _dlpfc_suite([r for r in c1_all if r["Cohort"] == "I-A" and r["Eval_Truth"] != "None"]),
        "c1_pr_eval_only": _dlpfc_suite([r for r in c1_pr if r["Eval_Truth"] != "None"]),
    }

    # Pre-alignment × geometric perturbation overlap & source-code locator tallies
    c1_needs = [r for r in c1_all if r["Starting_Pose"] == "Needs pre-align"]
    c1_needs_no_inf = [r for r in c1_needs if r["Pose_Evidence_Type"] != "Review inference"]
    c1_needs_jc = [r for r in c1_needs if r["Pub_Status"] != "Preprint"]
    sc_loc_rows = [r for r in unified if r["Pose_Evidence_Type"] == "Source code" and r["Pose_Code_Evidence"].strip()]
    c1_prealign_pert_overlap = {
        "all_needs_prealign": {
            "k": sum(1 for r in c1_needs if r["Perturbation"] == "Yes"),
            "n": len(c1_needs),
            "pct": pct(sum(1 for r in c1_needs if r["Perturbation"] == "Yes"), len(c1_needs)),
        },
        "excl_inferred": {
            "k": sum(1 for r in c1_needs_no_inf if r["Perturbation"] == "Yes"),
            "n": len(c1_needs_no_inf),
            "pct": pct(sum(1 for r in c1_needs_no_inf if r["Perturbation"] == "Yes"), len(c1_needs_no_inf)),
        },
        "jc_only": {
            "k": sum(1 for r in c1_needs_jc if r["Perturbation"] == "Yes"),
            "n": len(c1_needs_jc),
            "pct": pct(sum(1 for r in c1_needs_jc if r["Perturbation"] == "Yes"), len(c1_needs_jc)),
        },
        "pose_source_code_locators": {
            "total": len(sc_loc_rows),
            "needs_prealign": sum(1 for r in sc_loc_rows if r["Starting_Pose"] == "Needs pre-align"),
            "insensitive": sum(1 for r in sc_loc_rows if r["Starting_Pose"] == "Insensitive"),
            "line_level": sum(1 for r in sc_loc_rows if "#L" in r["Pose_Code_Evidence"]),
            "file_level": sum(1 for r in sc_loc_rows if "#L" not in r["Pose_Code_Evidence"]),
        },
    }

    # 3D reconstruction task breakdown (37 approaches: 5 I-A + 23 II-A + 9 II-B)
    t3d = [r for r in unified if r["Primary_Task"] == "3D or missing-section reconstruction"]
    t3d_ia = [r for r in t3d if r["Cohort"] == "I-A"]
    t3d_iia = [r for r in unified if r["Cohort"] == "II-A"]
    t3d_iib = [r for r in unified if r["Cohort"] == "II-B"]
    task_3d_breakdown = {
        "total": len(t3d),
        "c1_ia": len(t3d_ia),
        "c1_ia_designed_rel": sum(1 for r in t3d_ia if r["Designed_Reliability"] == "Yes"),
        "c2_total": len(c2_all),
        "c2_designed_rel": sum(1 for r in c2_all if r["Designed_Reliability"] == "Yes"),
        "ii_a_total": len(t3d_iia),
        "ii_a_supplied_frame": sum(1 for r in t3d_iia if r["Role_of_Geometry"] == "Predicts in a supplied spatial frame"),
        "ii_a_generates": sum(1 for r in t3d_iia if r["Role_of_Geometry"] == "Generates intervening tissue or positions"),
        "ii_a_known_answer": ka(t3d_iia),
        "ii_a_perturbation": sum(1 for r in t3d_iia if r["Perturbation"] == "Yes"),
        "ii_b_total": len(t3d_iib),
        "ii_b_known_answer": ka(t3d_iib),
        "ii_b_perturbation": sum(1 for r in t3d_iib if r["Perturbation"] == "Yes"),
    }

    # Empirical benchmark coverage across SABench (2026), Yao et al. (2026), Dong et al. (2025), Hu et al. (2024)
    bench_ids = set(EMPIRICAL_BENCHMARKS_16.keys())
    empirical_benchmarks = {
        "total_benchmarked": len(bench_ids),
        "total_n": len(unified),
        "total_pct": pct(len(bench_ids), len(unified)),
        "c1_benchmarked": sum(1 for r in c1_all if r["Method_ID"] in bench_ids),
        "c1_n": len(c1_all),
        "c1_pct": pct(sum(1 for r in c1_all if r["Method_ID"] in bench_ids), len(c1_all)),
        "c2_benchmarked": sum(1 for r in c2_all if r["Method_ID"] in bench_ids),
        "c2_n": len(c2_all),
        "c2_pct": pct(sum(1 for r in c2_all if r["Method_ID"] in bench_ids), len(c2_all)),
        "ii_a_benchmarked": sum(1 for r in t3d_iia if r["Method_ID"] in bench_ids),
        "ii_a_n": len(t3d_iia),
        "ii_a_pct": pct(sum(1 for r in t3d_iia if r["Method_ID"] in bench_ids), len(t3d_iia)),
        "by_benchmark": {
            "SABench (2026)": sum(1 for v in EMPIRICAL_BENCHMARKS_16.values() if "SABench" in v),
            "Yao (2026)": sum(1 for v in EMPIRICAL_BENCHMARKS_16.values() if "Yao" in v),
            "Hu (2024)": sum(1 for v in EMPIRICAL_BENCHMARKS_16.values() if "Hu" in v),
            "Dong (2025)": sum(1 for v in EMPIRICAL_BENCHMARKS_16.values() if "Dong" in v),
        },
        "dong_2025_note": "2 direct methods (SPIRAL, STAligner) plus 1 hybrid wrapper (GraphST-PASTE invoking PASTE)",
        "by_method": EMPIRICAL_BENCHMARKS_16,
    }

    figure3_families = {}
    if ev_rows:
        ev_by_id = {r["Method ID"]: r for r in ev_rows}
        for r in unified:
            pr = r["Principle"]
            fam = ev_by_id[r["Method_ID"]].get("Figure 3 family", "")
            figure3_families.setdefault(pr, Counter())[fam] += 1
        figure3_families = {pr: dict(cnt) for pr, cnt in sorted(figure3_families.items())}

    summary = {
        "n_total": len(unified),
        "n_methods_modules": sum(1 for r in unified if r["Unit"] == "Method or software module"),
        "n_workflows": sum(1 for r in unified if r["Unit"] == "Specialized workflow"),
        "cohorts_130": dict(Counter(r["Cohort"] for r in unified)),
        "c1_130": len(c1_all),
        "c2_130": len(c2_all),
        "c1_pr": len(c1_pr),
        "c2_pr": len(c2_pr),
        "c1_pp": len(c1_pp),
        "c2_pp": len(c2_pp),
        "n_pr": len(pr_all),
        "n_pp": len(pp_all),
        "tasks_130": dict(Counter(r["Primary_Task"] for r in unified)),
        "roles_130": dict(Counter(r["Role_of_Geometry"] for r in unified)),
        "principles_130": dict(Counter(r["Principle"] for r in unified)),
        "figure3_families": figure3_families,
        "coding_depth_130": dict(Counter(r["Coding_Depth"] for r in unified)),
        "name_provenance_130": dict(Counter(r["Name_Provenance"] for r in unified)),
        "pub_status_130": dict(Counter(r["Pub_Status"] for r in unified)),
        "years_130": dict(sorted(Counter(r["Year"] for r in unified).items())),
        "first_online_years_130": dict(sorted(Counter(r["First_Online_Year"] for r in unified).items())),
        "y2025_2026_130": sum(1 for r in unified if r["Year"] >= 2025),
        "languages_130": dict(Counter(r["Language"] for r in unified)),
        "install_130": dict(Counter(r["Install"] for r in unified)),
        "usable_code_130": sum(1 for r in unified if r["Install"] in ("pip/conda", "Source", "Scripts")),
        "repo_urls_130": sum(1 for r in unified if r["Code_URL"]),
        "github_stars_audited": {
            "n": len(stars_vals),
            "median": statistics.median(stars_vals),
            "lt20": sum(1 for v in stars_vals if v < 20),
            "lt20_pct": pct(sum(1 for v in stars_vals if v < 20), len(stars_vals)),
        },
        "transforms_130": dict(Counter(r["Transform"] for r in unified)),
        "table1_transforms": table1_transforms,
        "reliability_130": dict(Counter(r["Reliability"] for r in unified)),
        "reliability_c1": dict(Counter(r["Reliability"] for r in c1_all)),
        "reliability_c2": dict(Counter(r["Reliability"] for r in c2_all)),
        "reliability_c1_99": dict(Counter(r["Reliability"] for r in c1_all)),
        "reliability_c2_31": dict(Counter(r["Reliability"] for r in c2_all)),
        "designed_rel_130": sum(1 for r in unified if r["Designed_Reliability"] == "Yes"),
        "incidental_rel_130": sum(1 for r in unified if r["Reliability"] == "Incidental"),
        "none_rel_130": sum(1 for r in unified if r["Reliability"] == "None"),
        "structure_130": dict(Counter(r["Similar_Structure"] for r in unified)),
        "c1_structure": dict(Counter(r["Similar_Structure"] for r in c1_all)),
        "c2_structure": dict(Counter(r["Similar_Structure"] for r in c2_all)),
        "c1_structure_99": dict(Counter(r["Similar_Structure"] for r in c1_all)),
        "c2_structure_31": dict(Counter(r["Similar_Structure"] for r in c2_all)),
        "c1_overlap": dict(Counter(r["Overlap"] for r in c1_all)),
        "c1_overlap_99": dict(Counter(r["Overlap"] for r in c1_all)),
        "c1_pose": dict(Counter(r["Starting_Pose"] for r in c1_all)),
        "c1_pose_99": dict(Counter(r["Starting_Pose"] for r in c1_all)),
        "c1_pose_ev": {f"{k[0]} | {k[1]}": v for k, v in sorted(Counter((r["Starting_Pose"], r["Pose_Evidence_Type"]) for r in c1_all).items())},
        "c1_pose_ev_99": {f"{k[0]} | {k[1]}": v for k, v in sorted(Counter((r["Starting_Pose"], r["Pose_Evidence_Type"]) for r in c1_all).items())},
        "c1_pose_by_principle": pose_by_pr,
        "c1_pose_by_principle_99": pose_by_pr,
        "c1_batch": dict(Counter(r["Batch_Handling"] for r in c1_all)),
        "c1_batch_99": dict(Counter(r["Batch_Handling"] for r in c1_all)),
        "c1_xplat_batch": dict(Counter(r["Batch_Handling"] for r in c1_all if r["Cross_Platform"] == "Yes")),
        "c1_xplat_batch_99": dict(Counter(r["Batch_Handling"] for r in c1_all if r["Cross_Platform"] == "Yes")),
        "c2_batch": dict(Counter(r["Batch_Handling"] for r in c2_all)),
        "c2_batch_31": dict(Counter(r["Batch_Handling"] for r in c2_all)),
        "limitations_130": dict(Counter(r["Limitations_Section"] for r in unified)),
        "c1_eval_truth": dict(Counter(r["Eval_Truth"] for r in c1_all)),
        "c2_eval_truth": dict(Counter(r["Eval_Truth"] for r in c2_all)),
        "c1_pose_pert": sum(1 for r in c1_all if r["Perturbation"] == "Yes"),
        "c1_pose_pert_99": sum(1 for r in c1_all if r["Perturbation"] == "Yes"),
        "c2_upstream_pose_pert": 1,  # HoloGene only
        "c2_upstream_pose_pert_31": 1,  # legacy alias
        "c2_slice_dropout": sum(1 for r in c2_all if r["Perturbation"] == "Yes"),
        "c2_slice_dropout_31": sum(1 for r in c2_all if r["Perturbation"] == "Yes"),
        "dlpfc_130": {
            "total": sum(1 for r in unified if r["DLPFC"] == "Yes"),
            "c1": sum(1 for r in c1_all if r["DLPFC"] == "Yes"),
            "c2": sum(1 for r in c2_all if r["DLPFC"] == "Yes"),
        },
        "datasets_130": datasets_130,
        "pooled_by_period": {
            lbl: {"n": len(sub), "known_answer": ka(sub)}
            for lbl, sub in [
                ("2019-2024", [r for r in unified if r["Year"] <= 2024]),
                ("2025", [r for r in unified if r["Year"] == 2025]),
                ("2026", [r for r in unified if r["Year"] == 2026]),
            ]
        },
        "c1_by_period": {
            lbl: {
                "n": len(sub),
                "known_answer": ka(sub),
                "perturbation": sum(1 for r in sub if r["Perturbation"] == "Yes"),
                "annot": sum(1 for r in sub if r["Annot_Agreement"] == "Yes"),
                "designed_rel": sum(1 for r in sub if r["Designed_Reliability"] == "Yes"),
            }
            for lbl, sub in [
                ("2019-2024", [r for r in c1_all if r["Year"] <= 2024]),
                ("2025", [r for r in c1_all if r["Year"] == 2025]),
                ("2026", [r for r in c1_all if r["Year"] == 2026]),
            ]
        },
        "c2_by_period": {
            lbl: {
                "n": len(sub),
                "known_answer": ka(sub),
                "slice_dropout": sum(1 for r in sub if r["Perturbation"] == "Yes"),
            }
            for lbl, sub in [
                ("2019-2024", [r for r in c2_all if r["Year"] <= 2024]),
                ("2025", [r for r in c2_all if r["Year"] == 2025]),
                ("2026", [r for r in c2_all if r["Year"] == 2026]),
            ]
        },
        "fisher_primary": fisher_primary,
        "fisher_sensitivity": fisher_sensitivity,
        "n_fisher_primary": len(fisher_primary),
        "n_fisher_total": len(all_keys),
        "period_change_known_answer": run_period_cmh(unified, "Year"),
        "sensitivity_first_online_period": run_period_cmh(unified, "First_Online_Year"),
        "sensitivity_peer_reviewed_period": run_period_cmh(pr_all, "Year"),
        "sensitivity_pr_assumptions": pr_assumptions,
        "sensitivity_excluding_infrastructure": no_infra_summary,
        "sensitivity_preprint_coded_pr": preprint_coded_summary,
        "c2_vs_c1_known_answer_by_pub_status": c2_vs_c1_by_pub,
        "dlpfc_evaluated_only": dlpfc_evaluated_only,
        "c1_prealign_pert_overlap": c1_prealign_pert_overlap,
        "task_3d_breakdown": task_3d_breakdown,
        "empirical_benchmarks": empirical_benchmarks,
        "wilson_ci95": wilson_ci95,
    }

    (DATA / "stats_summary_130.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {DATA / 'stats_summary_130.json'} (uniform 130/130, {len(fisher_primary)} primary + {len(fisher_sensitivity)} sensitivity = {len(all_keys)} Fisher tests)")
    return summary

if __name__ == "__main__":
    folder=DATA/"selection_20261207"
    def read(name):
        with (folder/name).open(encoding="utf-8-sig",newline="") as f:
            return list(csv.DictReader(f))
    coded=read("unified_coding_130.csv")
    for row in coded:
        for key in ("Year", "First_Online_Year"):
            row[key]=int(row[key])
    evidence=read("evidence_en.csv")
    assert len(coded)==len(evidence)==130
    assert {x["Method_ID"] for x in coded}=={x["Method ID"] for x in evidence}
    result=compute_stats(coded,evidence)
    assert result["c1_130"]==98 and result["c2_130"]==32
    assert result["n_fisher_primary"]==13 and result["n_fisher_total"]==27
