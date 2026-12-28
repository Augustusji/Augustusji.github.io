# -*- coding: utf-8 -*-
"""WTT and TTS | Statistical replication of the December 2026 comparison.

Portable edition of the original analysis program. Uses the privately held
stage-one workbook. Numerical functions retain the original algorithms and
seeds. Exports CSV instead of Office documents. An optional CJK font enables
the original plotting routines with corrected tick and row labels.
Keep all regenerated files private. They may contain athlete-level data.
"""

from __future__ import annotations

import json
import math
import argparse
import statistics
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
SEED = 2026
BOOTSTRAP_REPS = 10_000
CV_FOLDS = 5
CV_REPEATS = 10

COLS = {
    "gender": "性别",
    "name": "运动员姓名",
    "bonus": "奖金金额（美元）",
    "original_bonus_rank": "奖金榜原始混合名次",
    "source_mixed_rank": "奖金榜筛选后混合名次",
    "source_gender_rank": "奖金榜性别内补位名次",
    "tts_points": "TTS积分",
    "tts_source_rank": "TTS名次",
    "wtt_points": "WTT积分",
    "wtt_source_rank": "WTT名次",
}

INK = (35, 45, 58)
MUTED = (90, 101, 114)
GRID = (225, 230, 236)
BLUE = (34, 112, 153)
ORANGE = (205, 105, 48)
GREEN = (54, 133, 105)
PURPLE = (124, 96, 158)
PALE_BLUE = (228, 239, 246)
PALE_ORANGE = (249, 237, 228)
WHITE = (255, 255, 255)


def _clean_number(value):
    if value is None or pd.isna(value):
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def _finite(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _beta_continued_fraction(a: float, b: float, x: float) -> float:
    max_iter = 240
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _regularized_beta(x: float, a: float, b: float) -> float:
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    log_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(log_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _beta_continued_fraction(a, b, x) / a
    return 1.0 - bt * _beta_continued_fraction(b, a, 1.0 - x) / b


def _student_t_cdf(t: float, df: float) -> float:
    if df <= 0:
        return float("nan")
    if t == 0:
        return 0.5
    x = df / (df + t * t)
    tail = 0.5 * _regularized_beta(x, df / 2.0, 0.5)
    return 1.0 - tail if t > 0 else tail


def _student_t_p_two_sided(t: float, df: float) -> float:
    if not _finite(t) or df <= 0:
        return float("nan")
    x = df / (df + float(t) ** 2)
    return min(1.0, max(0.0, _regularized_beta(x, df / 2.0, 0.5)))


def _student_t_critical(probability: float, df: float) -> float:
    lo, hi = 0.0, 20.0
    for _ in range(100):
        mid = (lo + hi) / 2.0
        if _student_t_cdf(mid, df) < probability:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def _rank_average(values: Iterable[float], descending: bool = True) -> np.ndarray:
    return pd.Series(list(values), dtype="float64").rank(method="average", ascending=not descending).to_numpy(dtype=float)


def _pearson(x: Iterable[float], y: Iterable[float]) -> float:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    if len(xa) < 2 or np.std(xa) == 0 or np.std(ya) == 0:
        return float("nan")
    return float(np.corrcoef(xa, ya)[0, 1])


def _spearman(x: Iterable[float], y: Iterable[float]) -> float:
    return _pearson(_rank_average(x, descending=False), _rank_average(y, descending=False))


def _kendall_details(x: Iterable[float], y: Iterable[float]) -> dict:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    n = len(xa)
    if n < 2:
        return {"tau": float("nan"), "p": float("nan"), "ci_low": float("nan"), "ci_high": float("nan"), "se": float("nan")}
    i, j = np.triu_indices(n, 1)
    dx = xa[i] - xa[j]
    dy = ya[i] - ya[j]
    tx = int(np.sum(dx == 0))
    ty = int(np.sum(dy == 0))
    comparable = (dx != 0) & (dy != 0)
    signs = np.sign(dx[comparable] * dy[comparable])
    score = float(np.sum(signs))
    n0 = n * (n - 1) / 2.0
    denom = math.sqrt(max(0.0, (n0 - tx) * (n0 - ty)))
    tau = score / denom if denom else float("nan")

    def tie_sums(values):
        _, counts = np.unique(values, return_counts=True)
        groups = counts[counts > 1].astype(float)
        s1 = float(np.sum(groups * (groups - 1) * (2 * groups + 5)))
        s2 = float(np.sum(groups * (groups - 1)))
        s3 = float(np.sum(groups * (groups - 1) * (groups - 2)))
        return s1, s2, s3

    t1, t2, t3 = tie_sums(xa)
    u1, u2, u3 = tie_sums(ya)
    var_s = (n * (n - 1) * (2 * n + 5) - t1 - u1) / 18.0
    if n > 2:
        var_s += (t2 * u2) / (2.0 * n * (n - 1))
        var_s += (t3 * u3) / (9.0 * n * (n - 1) * (n - 2))
    se = math.sqrt(max(var_s, 0.0)) / denom if denom else float("nan")
    z = score / math.sqrt(var_s) if var_s > 0 else 0.0
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return {"tau": tau, "p": p, "ci_low": tau - 1.96 * se, "ci_high": tau + 1.96 * se, "se": se}


def _pearson_details(x: Iterable[float], y: Iterable[float]) -> dict:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    n = len(xa)
    r = _pearson(xa, ya)
    if not _finite(r) or n < 3:
        return {"value": r, "p": float("nan"), "ci_low": float("nan"), "ci_high": float("nan")}
    if abs(r) >= 1.0:
        p, lo, hi = 0.0, r, r
    else:
        t = r * math.sqrt((n - 2) / max(1e-300, 1 - r * r))
        p = _student_t_p_two_sided(t, n - 2)
        z = math.atanh(r)
        se = 1.0 / math.sqrt(n - 3)
        lo, hi = math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se)
    return {"value": r, "p": p, "ci_low": lo, "ci_high": hi}


def _spearman_details(x: Iterable[float], y: Iterable[float]) -> dict:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    n = len(xa)
    rho = _spearman(xa, ya)
    if not _finite(rho) or n < 3:
        return {"value": rho, "p": float("nan"), "ci_low": float("nan"), "ci_high": float("nan")}
    if abs(rho) >= 1.0:
        p, lo, hi = 0.0, rho, rho
    else:
        t = rho * math.sqrt((n - 2) / max(1e-300, 1 - rho * rho))
        p = _student_t_p_two_sided(t, n - 2)
        z = math.atanh(rho)
        se = 1.0 / math.sqrt(n - 3)
        lo, hi = math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se)
    return {"value": rho, "p": p, "ci_low": lo, "ci_high": hi}


def _correlation_rows(df: pd.DataFrame, group_name: str, predictor_key: str, outcome_key: str) -> list[dict]:
    x = df[predictor_key].to_numpy(dtype=float)
    y = df[outcome_key].to_numpy(dtype=float)
    p = _pearson_details(x, y)
    s = _spearman_details(x, y)
    k = _kendall_details(x, y)
    return [
        {"样本": group_name, "榜单": "TTS" if predictor_key == "tts_points" else "WTT", "因变量": "奖金金额" if outcome_key == "bonus" else "ln(1+奖金金额)", "方法": "Pearson r", "系数": p["value"], "P值": p["p"], "95%CI下限": p["ci_low"], "95%CI上限": p["ci_high"], "样本数": len(df), "P值方法": "双侧t近似", "区间方法": "Fisher z近似"},
        {"样本": group_name, "榜单": "TTS" if predictor_key == "tts_points" else "WTT", "因变量": "奖金金额" if outcome_key == "bonus" else "ln(1+奖金金额)", "方法": "Spearman ρ", "系数": s["value"], "P值": s["p"], "95%CI下限": s["ci_low"], "95%CI上限": s["ci_high"], "样本数": len(df), "P值方法": "双侧t近似", "区间方法": "Fisher z近似"},
        {"样本": group_name, "榜单": "TTS" if predictor_key == "tts_points" else "WTT", "因变量": "奖金金额" if outcome_key == "bonus" else "ln(1+奖金金额)", "方法": "Kendall τ-b", "系数": k["tau"], "P值": k["p"], "95%CI下限": k["ci_low"], "95%CI上限": k["ci_high"], "样本数": len(df), "P值方法": "含并列修正的渐近正态近似", "区间方法": "含并列修正的渐近正态近似"},
    ]


def _ols_hc3(x: Iterable[float], y: Iterable[float]) -> dict:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    n = len(xa)
    if n < 4 or np.var(xa) == 0:
        return {k: float("nan") for k in ["intercept", "slope", "se_intercept", "se_slope", "ci_intercept_low", "ci_intercept_high", "ci_slope_low", "ci_slope_high", "p_intercept", "p_slope", "r2", "adj_r2", "rmse", "mae"]} | {"n": n}
    mx, my = float(np.mean(xa)), float(np.mean(ya))
    sxx = float(np.sum((xa - mx) ** 2))
    slope = float(np.sum((xa - mx) * (ya - my)) / sxx)
    intercept = my - slope * mx
    pred = intercept + slope * xa
    resid = ya - pred
    sse = float(np.sum(resid ** 2))
    sst = float(np.sum((ya - my) ** 2))
    r2 = 1.0 - sse / sst if sst else float("nan")
    adj = 1.0 - (1.0 - r2) * (n - 1) / (n - 2) if _finite(r2) and n > 2 else float("nan")

    # HC3 covariance for the intercept and slope in a one-predictor OLS model.
    inv = np.array([[1.0 / n + mx * mx / sxx, -mx / sxx], [-mx / sxx, 1.0 / sxx]], dtype=float)
    meat = np.zeros((2, 2), dtype=float)
    for xi, ei in zip(xa, resid):
        h = 1.0 / n + (xi - mx) ** 2 / sxx
        adj_resid = ei / max(1e-12, 1.0 - h)
        v = np.array([1.0, xi])
        meat += adj_resid ** 2 * np.outer(v, v)
    cov = inv @ meat @ inv
    se0, se1 = math.sqrt(max(0.0, cov[0, 0])), math.sqrt(max(0.0, cov[1, 1]))
    dfree = n - 2
    tcrit = _student_t_critical(0.975, dfree)
    t0 = intercept / se0 if se0 else float("inf")
    t1 = slope / se1 if se1 else float("inf")
    return {
        "n": n, "intercept": intercept, "slope": slope,
        "se_intercept": se0, "se_slope": se1,
        "ci_intercept_low": intercept - tcrit * se0, "ci_intercept_high": intercept + tcrit * se0,
        "ci_slope_low": slope - tcrit * se1, "ci_slope_high": slope + tcrit * se1,
        "p_intercept": _student_t_p_two_sided(t0, dfree), "p_slope": _student_t_p_two_sided(t1, dfree),
        "r2": r2, "adj_r2": adj,
        "rmse": math.sqrt(sse / n), "mae": float(np.mean(np.abs(resid))),
        "predictions": pred,
    }


def _cross_validate(x: Iterable[float], y: Iterable[float], seed: int, folds: int = CV_FOLDS, repeats: int = CV_REPEATS) -> dict:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    n = len(xa)
    k = min(folds, n)
    if k < 2:
        return {"folds": k, "repeats": repeats, "rmse": float("nan"), "mae": float("nan"), "r2": float("nan"), "repeat_metrics": []}
    rng = np.random.default_rng(seed)
    metrics = []
    for _ in range(repeats):
        perm = rng.permutation(n)
        fold_indices = np.array_split(perm, k)
        oof = np.full(n, np.nan, dtype=float)
        for test in fold_indices:
            train = np.setdiff1d(perm, test, assume_unique=False)
            fit = _ols_hc3(xa[train], ya[train])
            oof[test] = fit["intercept"] + fit["slope"] * xa[test]
        err = oof - ya
        denom = float(np.sum((ya - np.mean(ya)) ** 2))
        metrics.append({
            "rmse": math.sqrt(float(np.mean(err ** 2))),
            "mae": float(np.mean(np.abs(err))),
            "r2": 1.0 - float(np.sum(err ** 2)) / denom if denom else float("nan"),
        })
    return {
        "folds": k, "repeats": repeats,
        "rmse": float(np.mean([m["rmse"] for m in metrics])),
        "mae": float(np.mean([m["mae"] for m in metrics])),
        "r2": float(np.mean([m["r2"] for m in metrics])),
        "repeat_metrics": metrics,
    }


def _bootstrap_correlations(df: pd.DataFrame, group_name: str, reps: int, seed: int) -> tuple[dict, list[dict]]:
    a = df["tts_points"].to_numpy(dtype=float)
    b = df["wtt_points"].to_numpy(dtype=float)
    y = df["bonus"].to_numpy(dtype=float)
    n = len(df)
    rng = np.random.default_rng(seed)
    drho = np.empty(reps, dtype=float)
    dtau = np.empty(reps, dtype=float)
    for i in range(reps):
        idx = rng.integers(0, n, n)
        drho[i] = _spearman(a[idx], y[idx]) - _spearman(b[idx], y[idx])
        dtau[i] = _kendall_details(a[idx], y[idx])["tau"] - _kendall_details(b[idx], y[idx])["tau"]
    paired_valid = np.isfinite(drho) & np.isfinite(dtau)
    drho = drho[paired_valid]
    dtau = dtau[paired_valid]
    def summary(values):
        low, high = np.quantile(values, [0.025, 0.975])
        p = min(1.0, 2.0 * min(float(np.mean(values <= 0)), float(np.mean(values >= 0))))
        return {"estimate": float(np.mean(values)), "ci_low": float(low), "ci_high": float(high), "p_bootstrap": p, "valid_reps": int(len(values))}
    result = {"样本": group_name, "Spearman Δρ (TTS−WTT)": summary(drho), "Kendall Δτ (TTS−WTT)": summary(dtau)}
    rows = [{"样本": group_name, "重复": i + 1, "Spearman Δρ (TTS−WTT)": float(x), "Kendall Δτ (TTS−WTT)": float(yv)} for i, (x, yv) in enumerate(zip(drho, dtau))]
    return result, rows


def _lowess(x: Iterable[float], y: Iterable[float], frac: float = 0.45, points: int = 100) -> tuple[np.ndarray, np.ndarray]:
    xa = np.asarray(list(x), dtype=float)
    ya = np.asarray(list(y), dtype=float)
    order = np.argsort(xa)
    xa, ya = xa[order], ya[order]
    n = len(xa)
    k = max(3, min(n, int(math.ceil(frac * n))))
    grid = np.linspace(float(np.min(xa)), float(np.max(xa)), points)
    pred = []
    for x0 in grid:
        dist = np.abs(xa - x0)
        h = np.partition(dist, k - 1)[k - 1]
        if h <= 0:
            h = max(float(np.max(dist)), 1e-12)
        u = np.clip(dist / h, 0, 1)
        w = (1 - u ** 3) ** 3
        X = np.column_stack([np.ones(n), xa - x0])
        xtwx = X.T @ (w[:, None] * X)
        xtwy = X.T @ (w * ya)
        try:
            coef = np.linalg.solve(xtwx, xtwy)
            pred.append(float(coef[0]))
        except np.linalg.LinAlgError:
            pred.append(float(np.average(ya, weights=w)) if np.sum(w) else float(np.mean(ya)))
    return grid, np.asarray(pred)


def _load_master(INPUT_XLSX) -> tuple[pd.DataFrame, dict]:
    if not INPUT_XLSX.exists():
        raise FileNotFoundError(f"找不到上一阶段工作簿：{INPUT_XLSX}")
    raw = pd.read_excel(INPUT_XLSX, sheet_name="明细", header=4, usecols="B:M")
    raw = raw.dropna(how="all").copy()
    if len(raw) != 62:
        raise ValueError(f"预期从上一阶段工作簿读取62名共同样本，实际读取{len(raw)}行。")
    rename = {v: k for k, v in COLS.items()}
    data = raw.rename(columns=rename)
    required = list(COLS.keys())
    missing_columns = [c for c in required if c not in data.columns]
    if missing_columns:
        raise ValueError(f"工作簿缺少字段：{missing_columns}")
    # Ignore legacy difference columns from the first-stage workbook; all
    # comparison ranks and deviations below are recomputed on this sample.
    data = data[required].copy()
    if data[["gender","name"]].isna().any().any():
        raise ValueError("Missing athlete or group")
    data["gender"] = data["gender"].astype(str).str.strip()
    data["name"] = data["name"].astype(str).str.strip()
    numeric = ["bonus", "original_bonus_rank", "source_mixed_rank", "source_gender_rank", "tts_points", "tts_source_rank", "wtt_points", "wtt_source_rank"]
    for c in numeric:
        data[c] = pd.to_numeric(data[c], errors="coerce")
    if data[required].isna().any().any():
        raise ValueError("主字段存在缺失值；请先修复上一阶段工作簿，不得静默填补。")
    if data["name"].duplicated().any():
        raise ValueError("共同样本中存在重复姓名，需要先人工核查。")
    if (data[["bonus", "tts_points", "wtt_points"]] < 0).any().any():
        raise ValueError("奖金或积分存在负值，需要先核查。")
    if data.gender.value_counts().to_dict() != {"男子":33,"女子":29} or not data.name.str.len().all():
        raise ValueError("Expected 33 men and 29 women, each with a unique identifier.")
    if (not np.isfinite(data[numeric].to_numpy(float)).all() or (data.bonus <= 0).any()
            or not data.original_bonus_rank.between(1,113).all()
            or not data.original_bonus_rank.is_unique
            or not data.original_bonus_rank.is_monotonic_increasing
            or not data.bonus.is_monotonic_decreasing):
        raise ValueError("Check currency, eligibility, missing data and original prize order.")
    for field in ("tts_source_rank", "wtt_source_rank"):
        if not data[field].between(1,50).all() or data.duplicated(["gender",field]).any():
            raise ValueError("Check the original ranking positions.")
    data["log_bonus"] = np.log1p(data["bonus"].to_numpy(dtype=float))
    data["match_status"] = "奖金榜前113名与TTS、WTT共同匹配"
    data["missing_status"] = "主要字段完整；奖金为奖金榜已列示正值"
    for col in ["tts_points", "wtt_points"]:
        data[f"{col}_z"] = data.groupby("gender")[col].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
    # Rank all three measures on the same retained sample, separately by sex.
    for key, source, descending in [
        ("prize_rank_sample", "bonus", True),
        ("tts_rank_sample", "tts_points", True),
        ("wtt_rank_sample", "wtt_points", True),
    ]:
        data[key] = data.groupby("gender", sort=False)[source].rank(method="average", ascending=not descending)
    data["D_TTS"] = data["tts_rank_sample"] - data["prize_rank_sample"]
    data["D_WTT"] = data["wtt_rank_sample"] - data["prize_rank_sample"]
    data["abs_D_TTS"] = data["D_TTS"].abs()
    data["abs_D_WTT"] = data["D_WTT"].abs()
    data["delta_abs_D_TTS_minus_WTT"] = data["abs_D_TTS"] - data["abs_D_WTT"]
    data["closer_to_prize"] = np.select(
        [data["delta_abs_D_TTS_minus_WTT"] > 0, data["delta_abs_D_TTS_minus_WTT"] < 0],
        ["WTT", "TTS"], default="相同",
    )
    counts = data["gender"].value_counts().to_dict()
    metadata = {
        "input_file": "private input",
        "sheet": "明细",
        "rows": int(len(data)),
        "gender_counts": {str(k): int(v) for k, v in counts.items()},
        "confirmed_currency": "USD",
        "prize_scope": "仅奖金榜截图所列前113名；未列出的运动员不视为零奖金。",
        "period": "用户确认三表统计周期相同；奖金截图未记录明确起止日期。",
        "source_ranking_periods": "TTS截图为2026年12月期；WTT截图标注2026年第51周（12月14日）。",
    }
    return data, metadata


def _build_quality(data: pd.DataFrame, metadata: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    required = ["gender", "name", "bonus", "tts_points", "wtt_points", "tts_source_rank", "wtt_source_rank"]
    field_rows = []
    for c in data.columns:
        if c in required:
            field_rows.append({
                "字段": c,
                "有效记录": int(data[c].notna().sum()),
                "缺失记录": int(data[c].isna().sum()),
                "重复值记录": int(data[c].duplicated().sum()) if c == "name" else "不适用",
                "最小值": float(data[c].min()) if pd.api.types.is_numeric_dtype(data[c]) else "",
                "最大值": float(data[c].max()) if pd.api.types.is_numeric_dtype(data[c]) else "",
            })
    tie_rows = []
    for gender, sub in data.groupby("gender"):
        for label, col in [("奖金金额", "bonus"), ("TTS积分", "tts_points"), ("WTT积分", "wtt_points")]:
            groups = sub.groupby(col).size()
            tie_rows.append({"性别": gender, "变量": label, "并列数值组": int((groups > 1).sum()), "并列运动员数": int(groups[groups > 1].sum())})
    summary_rows = [
        {"检查项": "共同样本记录数", "结果": len(data), "说明": "来自上一阶段已整理Excel；仅纳入奖金榜前113名中同时出现在TTS和WTT榜单的运动员。"},
        {"检查项": "男子样本", "结果": int((data.gender == "男子").sum()), "说明": "各性别分别分析。"},
        {"检查项": "女子样本", "结果": int((data.gender == "女子").sum()), "说明": "各性别分别分析。"},
        {"检查项": "主字段缺失", "结果": int(data[required].isna().sum().sum()), "说明": "未填补未出现在奖金榜的运动员；本共同样本中的奖金均来自榜单正值。"},
        {"检查项": "重复运动员姓名", "结果": int(data.name.duplicated().sum()), "说明": "按上一阶段统一姓名检查。"},
        {"检查项": "奖金为零或负数", "结果": int((data.bonus <= 0).sum()), "说明": "范围只包含奖金榜已列出的正奖金运动员。"},
        {"检查项": "币种", "结果": "USD", "说明": "由用户确认截图中的$为美元。"},
        {"检查项": "奖金榜覆盖", "结果": "前113名节选", "说明": "仅研究该节选中可匹配到两榜积分的人员；第114名以后不纳入，也不赋零奖金。"},
        {"检查项": "样本内排名", "结果": "按性别和同一共同样本重算", "说明": "积分与奖金均按降序，平均秩处理并列。"},
        {"检查项": "原始姓名拼写", "结果": "工作簿未保留逐来源原始拼写", "说明": "姓名映射表复用上一阶段确认的统一显示名，不声称是截图逐字转录。"},
    ]
    return pd.DataFrame(summary_rows), pd.DataFrame(field_rows), pd.DataFrame(tie_rows)


def _correlation_analysis(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    for group_name, sub in [("总体", data), ("男子", data[data.gender == "男子"]), ("女子", data[data.gender == "女子"])]:
        for predictor in ["tts_points", "wtt_points"]:
            for outcome in ["bonus", "log_bonus"]:
                rows.extend(_correlation_rows(sub, group_name, predictor, outcome))
    full = pd.DataFrame(rows)
    pooled = full[(full["样本"] == "总体") & (full["因变量"] == "奖金金额")].copy()
    return full, pooled


def _regression_analysis(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    model_rows, cv_rows = [], []
    groups = [("总体", data), ("男子", data[data.gender == "男子"]), ("女子", data[data.gender == "女子"])]
    for gi, (group_name, sub) in enumerate(groups):
        y = sub["log_bonus"].to_numpy(dtype=float)
        for platform, xcol in [("TTS", "tts_points"), ("WTT", "wtt_points")]:
            fit = _ols_hc3(sub[xcol], y)
            model_rows.append({
                "样本": group_name, "榜单": platform, "因变量": "ln(1+奖金金额)", "自变量": f"{platform}积分", "样本数": fit["n"],
                "截距": fit["intercept"], "积分系数": fit["slope"], "稳健标准误_HC3": fit["se_slope"],
                "系数95%CI下限": fit["ci_slope_low"], "系数95%CI上限": fit["ci_slope_high"], "系数P值": fit["p_slope"],
                "R²": fit["r2"], "调整R²": fit["adj_r2"], "训练RMSE": fit["rmse"], "训练MAE": fit["mae"],
                "标准化系数": fit["slope"] * float(np.std(sub[xcol], ddof=1)) / float(np.std(y, ddof=1)),
            })
            cv = _cross_validate(sub[xcol], y, seed=SEED + gi)
            cv_rows.append({
                "样本": group_name, "榜单": platform, "K折": cv["folds"], "重复次数": cv["repeats"], "随机种子": SEED + gi,
                "CV_RMSE均值": cv["rmse"], "CV_MAE均值": cv["mae"], "CV_R²均值": cv["r2"],
            })
    return pd.DataFrame(model_rows), pd.DataFrame(cv_rows)


def _topk_analysis(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for gender, sub in data.groupby("gender", sort=False):
        n = len(sub)
        rank_cols = {"奖金榜": "prize_rank_sample", "TTS": "tts_rank_sample", "WTT": "wtt_rank_sample"}
        for k in [10, 20, 50, 100]:
            effective = min(k, n)
            sets = {label: set(sub.loc[sub[col] <= effective, "name"]) for label, col in rank_cols.items()}
            sizes = {label: len(v) for label, v in sets.items()}
            for left, right in [("TTS", "奖金榜"), ("WTT", "奖金榜"), ("TTS", "WTT")]:
                inter = sets[left] & sets[right]
                union = sets[left] | sets[right]
                rows.append({
                    "性别": gender, "请求K": k, "样本数": n, "有效K=min(K,N)": effective,
                    "对比": f"{left} vs {right}", "左侧实际入选数": sizes[left], "右侧实际入选数": sizes[right],
                    "交集人数": len(inter), "并集人数": len(union), "按请求K计算Overlap@K": len(inter) / k,
                    "样本内有效重合率": len(inter) / effective if effective else float("nan"),
                    "Jaccard": len(inter) / len(union) if union else float("nan"),
                    "样本不足K": "是" if n < k else "否",
                    "处理说明": f"共同样本N={n}，使用有效K={effective}；Overlap@K仍按请求K={k}作固定分母。" if n < k else "K范围内按样本内平均秩选取。",
                })
    return pd.DataFrame(rows)


def _quantile_analysis(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    labels = ["前20%", "20%–40%", "40%–60%", "60%–80%", "后20%"]
    for gender, sub in data.groupby("gender", sort=False):
        for platform, rank_col in [("TTS", "tts_rank_sample"), ("WTT", "wtt_rank_sample")]:
            d = sub.copy()
            n = len(d)
            pct = d[rank_col] / n
            q = np.ceil(pct * 5).clip(1, 5).astype(int)
            d["分组"] = [labels[i - 1] for i in q]
            for label in labels:
                g = d[d["分组"] == label]
                amount = g["bonus"]
                rows.append({
                    "性别": gender, "榜单": platform, "积分分位组": label, "运动员人数": len(g),
                    "平均奖金_USD": float(amount.mean()) if len(g) else float("nan"),
                    "奖金中位数_USD": float(amount.median()) if len(g) else float("nan"),
                    "奖金总额_USD": float(amount.sum()) if len(g) else 0.0,
                    "奖金总额占比": float(amount.sum() / d["bonus"].sum()) if len(g) else 0.0,
                    "正奖金比例": float((amount > 0).mean()) if len(g) else float("nan"),
                    "并列秩说明": "按平均秩比例切分；同积分并列运动员不拆开。",
                })
    return pd.DataFrame(rows)


def _concentration_analysis(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    groups = [("总体", data)] + [(gender, sub) for gender, sub in data.groupby("gender", sort=False)]
    for sample, group in groups:
        total = float(group["bonus"].sum())
        for k in [1, 3, 5, 10, 20, 50]:
            prize_pick = group.sort_values("bonus", ascending=False).head(k)
            rows.append({"样本": sample, "体系": "奖金榜样本", "K口径": "合计", "K": k, "实际入选数": len(prize_pick), "奖金总额_USD": float(prize_pick.bonus.sum()), "占对应样本奖金总额": float(prize_pick.bonus.sum() / total), "对应样本奖金总额_USD": total})
            for platform, rank_col in [("TTS", "tts_rank_sample"), ("WTT", "wtt_rank_sample")]:
                if sample == "总体":
                    picks = []
                    for _, sub in group.groupby("gender", sort=False):
                        picks.extend(sub[sub[rank_col] <= min(k, len(sub))].index.to_list())
                    selected = group.loc[picks]
                    k_label = "每性别前K"
                else:
                    selected = group[group[rank_col] <= min(k, len(group))]
                    k_label = "性别内前K"
                rows.append({"样本": sample, "体系": platform, "K口径": k_label, "K": k, "实际入选数": len(selected), "奖金总额_USD": float(selected.bonus.sum()), "占对应样本奖金总额": float(selected.bonus.sum() / total), "对应样本奖金总额_USD": total})
    return pd.DataFrame(rows)


def _individual_analysis(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    out = data.copy()
    out["最大绝对偏差"] = out[["abs_D_TTS", "abs_D_WTT"]].max(axis=1)
    out["两榜名次差绝对值"] = (out["tts_rank_sample"] - out["wtt_rank_sample"]).abs()
    out["TTS与奖金差异方向"] = np.where(out["D_TTS"] > 0, "TTS名次数字较大", np.where(out["D_TTS"] < 0, "TTS名次数字较小", "相同"))
    out["WTT与奖金差异方向"] = np.where(out["D_WTT"] > 0, "WTT名次数字较大", np.where(out["D_WTT"] < 0, "WTT名次数字较小", "相同"))
    order = out.sort_values("最大绝对偏差", ascending=False)
    cats = pd.DataFrame([
        {"类别": "B榜（WTT）绝对偏差更小", "人数": int((out["closer_to_prize"] == "WTT").sum())},
        {"类别": "A榜（TTS）绝对偏差更小", "人数": int((out["closer_to_prize"] == "TTS").sum())},
        {"类别": "两榜偏差相同", "人数": int((out["closer_to_prize"] == "相同").sum())},
        {"类别": "两榜均与奖金名次差至少10位", "人数": int(((out["abs_D_TTS"] >= 10) & (out["abs_D_WTT"] >= 10)).sum())},
    ])
    return order, cats


def _ranking_comparison(data: pd.DataFrame, topk: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    corrs = []
    score_desc = []
    for group_name, sub in [("总体", data), ("男子", data[data.gender == "男子"]), ("女子", data[data.gender == "女子"])]:
        pear = _pearson_details(sub["tts_points"], sub["wtt_points"])
        spear = _spearman_details(sub["tts_points"], sub["wtt_points"])
        kend = _kendall_details(sub["tts_points"], sub["wtt_points"])
        corrs.extend([
            {"样本": group_name, "方法": "Pearson r", "系数": pear["value"], "P值": pear["p"], "95%CI下限": pear["ci_low"], "95%CI上限": pear["ci_high"], "样本数": len(sub)},
            {"样本": group_name, "方法": "Spearman ρ", "系数": spear["value"], "P值": spear["p"], "95%CI下限": spear["ci_low"], "95%CI上限": spear["ci_high"], "样本数": len(sub)},
            {"样本": group_name, "方法": "Kendall τ-b", "系数": kend["tau"], "P值": kend["p"], "95%CI下限": kend["ci_low"], "95%CI上限": kend["ci_high"], "样本数": len(sub)},
        ])
    for gender, sub in data.groupby("gender", sort=False):
        for platform, source, rank_col in [("TTS", "tts_points", "tts_rank_sample"), ("WTT", "wtt_points", "wtt_rank_sample")]:
            score_desc.append({
                "性别": gender, "榜单": platform, "人数": len(sub), "积分均值": float(sub[source].mean()),
                "积分标准差": float(sub[source].std(ddof=1)), "积分中位数": float(sub[source].median()),
                "积分最小值": float(sub[source].min()), "积分最大值": float(sub[source].max()),
                "积分样本内平均名次": float(sub[rank_col].mean()),
                "Z分数均值": float(((sub[source] - sub[source].mean()) / sub[source].std(ddof=1)).mean()),
                "Z分数标准差": float(((sub[source] - sub[source].mean()) / sub[source].std(ddof=1)).std(ddof=1)),
            })
    rank_diff = data[["gender", "name", "tts_rank_sample", "wtt_rank_sample", "prize_rank_sample"]].copy()
    rank_diff["TTS名次减WTT名次"] = rank_diff["tts_rank_sample"] - rank_diff["wtt_rank_sample"]
    rank_diff["绝对名次差"] = rank_diff["TTS名次减WTT名次"].abs()
    return pd.DataFrame(corrs), pd.DataFrame(score_desc), rank_diff.sort_values("绝对名次差", ascending=False)


def _sensitivity_analysis(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    top_order = data.sort_values("bonus", ascending=False).reset_index(drop=True)
    for exclude_k in [0, 1, 3, 5]:
        excluded = set(top_order.head(exclude_k)["name"]) if exclude_k else set()
        d = data[~data["name"].isin(excluded)]
        for group_name, sub in [("总体", d), ("男子", d[d.gender == "男子"]), ("女子", d[d.gender == "女子"])]:
            for platform, xcol in [("TTS", "tts_points"), ("WTT", "wtt_points")]:
                for method, result in [
                    ("Pearson r", _pearson_details(sub[xcol], sub["bonus"])),
                    ("Spearman ρ", _spearman_details(sub[xcol], sub["bonus"])),
                    ("Kendall τ-b", _kendall_details(sub[xcol], sub["bonus"])),
                ]:
                    coeff = result.get("value", result.get("tau"))
                    rows.append({"排除奖金榜前K名": exclude_k, "样本": group_name, "榜单": platform, "方法": method, "系数": coeff, "P值": result["p"], "样本数": len(sub), "移除运动员": ", ".join(top_order.head(exclude_k)["name"].tolist()) if exclude_k else "无"})
    rows.extend([
        {"排除奖金榜前K名": "样本口径", "样本": "共同样本", "榜单": "TTS/WTT", "方法": "正奖金范围", "系数": 62, "P值": None, "样本数": 62, "移除运动员": "在限定的奖金榜前113名内，三表共同样本与可确认奖金样本均为62人；未列在节选中的人不设为0。"},
    ])
    return pd.DataFrame(rows)


def _bootstrap_analysis(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    summary_rows = []
    draw_rows = []
    summaries = {}
    for i, (group_name, sub) in enumerate([("总体", data), ("男子", data[data.gender == "男子"]), ("女子", data[data.gender == "女子"]) ]):
        result, draws = _bootstrap_correlations(sub, group_name, BOOTSTRAP_REPS, SEED + i)
        summaries[group_name] = result
        for metric, values in [("Spearman Δρ (TTS−WTT)", result["Spearman Δρ (TTS−WTT)"]), ("Kendall Δτ (TTS−WTT)", result["Kendall Δτ (TTS−WTT)"])]:
            direction = "A榜（TTS）更高" if values["ci_low"] > 0 else "B榜（WTT）更高" if values["ci_high"] < 0 else "95%区间包含0，差异未明确"
            summary_rows.append({"样本": group_name, "比较指标": metric, "Δ估计值": values["estimate"], "95%CI下限": values["ci_low"], "95%CI上限": values["ci_high"], "Bootstrap双侧P值": values["p_bootstrap"], "有效重复次数": values["valid_reps"], "判断": direction, "随机种子": SEED + i})
        draw_rows.extend(draws)
    return pd.DataFrame(summary_rows), pd.DataFrame(draw_rows), summaries


def _name_mapping(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in data.iterrows():
        for source in ["奖金榜", "TTS积分榜", "WTT积分榜"]:
            rows.append({
                "原始姓名（上一阶段工作簿）": r["name"], "标准化姓名": r["name"], "所属数据表": source,
                "建议匹配对象": r["name"], "匹配置信度": "高：沿用上一阶段已整理的三表共同样本",
                "需要人工确认": "否", "匹配依据": "上一阶段明细表中该运动员已有奖金、TTS与WTT三个数值记录。",
                "说明": "上一阶段工作簿未保留截图逐来源原始拼写；本表复用其统一显示名，不是截图原文逐字转录。",
            })
    return pd.DataFrame(rows)


def _safe_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.replace({np.inf: np.nan, -np.inf: np.nan})


def _format_value(value, digits=4):
    if value is None or pd.isna(value):
        return "NA"
    if isinstance(value, (int, np.integer)):
        return f"{int(value):,}"
    if isinstance(value, (float, np.floating)):
        return f"{float(value):,.{digits}f}"
    return str(value)


def _font(size: int):
    return ImageFont.truetype(FONT_FILE, size)


def _canvas(title: str, width: int = 2000, height: int = 1320):
    im = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(im)
    draw.text((width / 2, 62), title, font=_font(42), fill=INK, anchor="mm")
    return im, draw


def _axes(draw, box, xlim, ylim, xlabel, ylabel, xticks=None, yticks=None, yfmt=None):
    left, top, right, bottom = box
    draw.line((left, bottom, right, bottom), fill=INK, width=3)
    draw.line((left, top, left, bottom), fill=INK, width=3)
    xticks = xticks if xticks is not None else np.linspace(xlim[0], xlim[1], 5)
    yticks = yticks if yticks is not None else np.linspace(ylim[0], ylim[1], 5)
    for v in xticks:
        x = left + (v - xlim[0]) / (xlim[1] - xlim[0]) * (right - left)
        draw.line((x, top, x, bottom), fill=GRID, width=1)
        draw.text((x, bottom + 28), (str([10,20,50,100][int(v)-1]) if xlabel=="请求K值" else f"{v:.1f}" if xlim in [(-1,1),(-0.8,0.8)] else f"{v:g}" if "D_TTS" in xlabel else _format_value(v, 0)), font=_font(22), fill=MUTED, anchor="mt")
    for v in yticks:
        y = bottom - (v - ylim[0]) / (ylim[1] - ylim[0]) * (bottom - top)
        draw.line((left, y, right, y), fill=GRID, width=1)
        label = yfmt(v) if yfmt else (f"{v:.1f}" if "ln(" in ylabel or "D_WTT" in ylabel else _format_value(v, 0))
        draw.text((left - 20, y), label, font=_font(21), fill=MUTED, anchor="rm")
    draw.text(((left + right) / 2, bottom + 82), xlabel, font=_font(25), fill=INK, anchor="mm")
    lab = Image.new("RGBA", (620, 54), (255, 255, 255, 0))
    ImageDraw.Draw(lab).text((310, 27), ylabel, font=_font(25), fill=INK, anchor="mm")
    lab = lab.rotate(90, expand=True)
    im = draw._image
    im.paste(lab, (8, int(top + (bottom - top - lab.height) / 2)), lab)


def _map_point(box, x, y, xlim, ylim):
    left, top, right, bottom = box
    px = left + (x - xlim[0]) / (xlim[1] - xlim[0]) * (right - left)
    py = bottom - (y - ylim[0]) / (ylim[1] - ylim[0]) * (bottom - top)
    return px, py


def _draw_marker(draw, x, y, color, hollow=False, shape="circle", size=7):
    fill = WHITE if hollow else color
    if shape == "square":
        draw.rectangle((x - size, y - size, x + size, y + size), fill=fill, outline=color, width=2)
    elif shape == "triangle":
        pts = [(x, y - size - 2), (x - size - 1, y + size), (x + size + 1, y + size)]
        draw.polygon(pts, fill=fill, outline=color)
    else:
        draw.ellipse((x - size, y - size, x + size, y + size), fill=fill, outline=color, width=2)


def _draw_series_legend(draw, x, y, entries):
    step = 390
    for i, (label, color, shape) in enumerate(entries):
        px = x + i * step
        _draw_marker(draw, px, y, color, shape=shape, size=7)
        draw.text((px + 18, y), label, font=_font(22), fill=INK, anchor="lm")


def _save_png(im: Image.Image, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, format="PNG", dpi=(300, 300), optimize=True)


def _plot_scatter(data: pd.DataFrame, output: Path, ycol: str, ylabel: str, title: str, ytransform=None, yfmt=None, add_lowess=True):
    im, draw = _canvas(title)
    panels = [("男子", "TTS", "tts_points", BLUE), ("男子", "WTT", "wtt_points", ORANGE),
              ("女子", "TTS", "tts_points", BLUE), ("女子", "WTT", "wtt_points", ORANGE)]
    boxes = [(200, 180, 970, 625), (1080, 180, 1850, 625), (200, 715, 970, 1160), (1080, 715, 1850, 1160)]
    for (gender, platform, xcol, color), box in zip(panels, boxes):
        sub = data[data["gender"] == gender]
        subx = sub[xcol].to_numpy(float)
        suby = sub[ycol].to_numpy(float)
        if ytransform:
            suby = ytransform(suby)
        xpad = (subx.max() - subx.min()) * 0.08 or 1
        ypad = (suby.max() - suby.min()) * 0.08 or 0.1
        xlim = (float(subx.min() - xpad), float(subx.max() + xpad))
        ylim = (float(suby.min() - ypad), float(suby.max() + ypad))
        xticks = np.linspace(*xlim, 5)
        yticks = np.linspace(*ylim, 5)
        _axes(draw, box, xlim, ylim, f"{platform}积分", ylabel, xticks, yticks, yfmt)
        draw.text((box[0], box[1] - 38), f"{gender} · {platform}", font=_font(26), fill=color)
        for xv, yv in zip(subx, suby):
            px, py = _map_point(box, xv, yv, xlim, ylim)
            _draw_marker(draw, px, py, color, hollow=(gender == "女子"), size=7)
        if add_lowess:
            xx, yy = _lowess(subx, suby)
            coords = [_map_point(box, xv, yv, xlim, ylim) for xv, yv in zip(xx, yy)]
            draw.line(coords, fill=color, width=5, joint="curve")
    draw.text((1000, 1260), "按性别分别绘图；曲线为LOWESS", font=_font(22), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_correlations(corr: pd.DataFrame, output: Path):
    im, draw = _canvas("分性别奖金相关性：TTS与WTT积分")
    boxes = [(210, 180, 960, 1050), (1040, 180, 1790, 1050)]
    order = [("Pearson r", "TTS"), ("Pearson r", "WTT"), ("Spearman ρ", "TTS"), ("Spearman ρ", "WTT"), ("Kendall τ-b", "TTS"), ("Kendall τ-b", "WTT")]
    xlim, ylim = (-1, 1), (0, 7)
    ylabels = ["Pearson TTS", "Pearson WTT", "Spearman TTS", "Spearman WTT", "Kendall TTS", "Kendall WTT"]
    for gender, box in zip(["男子", "女子"], boxes):
        vals = corr[(corr["样本"] == gender) & (corr["因变量"] == "奖金金额")]
        _axes(draw, box, xlim, ylim, "相关系数", "方法与榜单", [-1, -0.5, 0, 0.5, 1], [1, 2, 3, 4, 5, 6], lambda v: ylabels[6-int(v)])
        draw.text((box[0], box[1] - 38), gender, font=_font(27), fill=INK)
        for pos, (method, platform) in enumerate(order, start=1):
            r = vals[(vals["方法"] == method) & (vals["榜单"] == platform)].iloc[0]
            y = 7 - pos
            color = BLUE if platform == "TTS" else ORANGE
            xlo, _ = _map_point(box, r["95%CI下限"], y, xlim, ylim)
            xhi, _ = _map_point(box, r["95%CI上限"], y, xlim, ylim)
            xv, yv = _map_point(box, r["系数"], y, xlim, ylim)
            draw.line((xlo, yv, xhi, yv), fill=color, width=5)
            draw.ellipse((xv - 9, yv - 9, xv + 9, yv + 9), fill=color)
            draw.text((min(box[2] - 10, xv + 18), yv), f"{r['系数']:.3f}", font=_font(19), fill=color, anchor="lm")
    draw.text((1000, 1150), "TTS为蓝色，WTT为橙色；线段为95%置信区间", font=_font(22), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_regression(data: pd.DataFrame, output: Path):
    im, draw = _canvas("分性别回归：TTS与WTT积分和对数奖金")
    panels = [("男子", "TTS", "tts_points", BLUE), ("男子", "WTT", "wtt_points", ORANGE),
              ("女子", "TTS", "tts_points", BLUE), ("女子", "WTT", "wtt_points", ORANGE)]
    boxes = [(200, 180, 970, 625), (1080, 180, 1850, 625), (200, 715, 970, 1160), (1080, 715, 1850, 1160)]
    for (gender, platform, xcol, color), box in zip(panels, boxes):
        sub = data[data["gender"] == gender]
        x = sub[xcol].to_numpy(float)
        y = sub["log_bonus"].to_numpy(float)
        xpad = (x.max() - x.min()) * 0.08
        ypad = (y.max() - y.min()) * 0.08
        xlim, ylim = (float(x.min()-xpad), float(x.max()+xpad)), (float(y.min()-ypad), float(y.max()+ypad))
        _axes(draw, box, xlim, ylim, f"{platform}积分", "ln(1+奖金金额)")
        draw.text((box[0], box[1] - 38), f"{gender} · {platform}", font=_font(25), fill=color)
        for xv, yv in zip(x, y):
            px, py = _map_point(box, xv, yv, xlim, ylim)
            _draw_marker(draw, px, py, color, hollow=(gender == "女子"), size=6)
        fit = _ols_hc3(x, y)
        line_x = np.linspace(xlim[0], xlim[1], 80)
        line_y = fit["intercept"] + fit["slope"] * line_x
        draw.line([_map_point(box, xv, yv, xlim, ylim) for xv, yv in zip(line_x, line_y)], fill=color, width=4)
        lx, ly = _lowess(x, y)
        draw.line([_map_point(box, xv, yv, xlim, ylim) for xv, yv in zip(lx, ly)], fill=GREEN, width=4)
    draw.text((1000, 1260), "四个面板分别拟合：直线=OLS，绿色曲线=LOWESS", font=_font(22), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_topk(topk: pd.DataFrame, output: Path):
    im, draw = _canvas("TTS、WTT与奖金榜的Top-K重合率")
    box = (220, 170, 1830, 980)
    xlim, ylim = (0, 4.5), (0, 1.05)
    _axes(draw, box, xlim, ylim, "请求K值", "样本内有效重合率", [1, 2, 3, 4], [0, .2, .4, .6, .8, 1.0], lambda v: f"{v:.1f}")
    xpos = {10: 1, 20: 2, 50: 3, 100: 4}
    for gi, (gender, color) in enumerate([("男子", BLUE), ("女子", ORANGE)]):
        offset = -0.09 if gender == "男子" else 0.09
        for k in [10, 20, 50, 100]:
            rows = topk[(topk["性别"] == gender) & (topk["请求K"] == k) & (topk["对比"].isin(["TTS vs 奖金榜", "WTT vs 奖金榜"]))]
            for ri, (_, r) in enumerate(rows.iterrows()):
                x = xpos[k] + offset + (ri - .5) * .14
                y = float(r["样本内有效重合率"])
                px, py = _map_point(box, x, y, xlim, ylim)
                col = BLUE if "TTS" in r["对比"] else ORANGE
                _draw_marker(draw, px, py, col, hollow=(gender == "女子"), shape="circle" if ri == 0 else "square", size=9)
    draw.text((510, 1080), "颜色：TTS蓝、WTT橙；实心：男子，空心：女子", font=_font(22), fill=MUTED, anchor="mm")
    draw.text((1300, 1080), "K大于样本量时使用有效K=min(K,N)，表内另列固定K分母指标", font=_font(20), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_quantile(data: pd.DataFrame, qdata: pd.DataFrame, output: Path, platform: str):
    im, draw = _canvas(f"{platform}积分分位组与奖金分布")
    box = (250, 180, 1800, 990)
    groups = ["前20%", "20%–40%", "40%–60%", "60%–80%", "后20%"]
    xlim, ylim = (0.5, 5.5), (0, float(data["bonus"].max()) * 1.12)
    _axes(draw, box, xlim, ylim, "积分分位组", "奖金中位数（美元）", [1, 2, 3, 4, 5], np.linspace(0, ylim[1], 6), lambda v: f"${v/1000:.0f}k")
    rank_col = "tts_rank_sample" if platform == "TTS" else "wtt_rank_sample"
    color = BLUE if platform == "TTS" else ORANGE
    for gender, offset in [("男子", -0.08), ("女子", 0.08)]:
        rows = qdata[(qdata["榜单"] == platform) & (qdata["性别"] == gender)].set_index("积分分位组")
        pts = []
        for i, label in enumerate(groups, start=1):
            r = rows.loc[label]
            if pd.isna(r["奖金中位数_USD"]):
                continue
            px, py = _map_point(box, i + offset, r["奖金中位数_USD"], xlim, ylim)
            pts.append((px, py))
            _draw_marker(draw, px, py, color, hollow=(gender == "女子"), shape="circle" if gender == "男子" else "square", size=10)
        if len(pts) > 1:
            draw.line(pts, fill=color if gender == "男子" else PURPLE, width=3)
    draw.text((650, 1090), "蓝/橙：男子中位数线；紫线/空心方块：女子中位数；具体分组人数见分组表", font=_font(21), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_quantile_compare(qdata: pd.DataFrame, output: Path):
    im, draw = _canvas("两套排名的奖金中位数分位对照")
    box = (250, 180, 1800, 980)
    groups = ["前20%", "20%–40%", "40%–60%", "60%–80%", "后20%"]
    maxy = float(qdata["奖金中位数_USD"].max()) * 1.15
    xlim, ylim = (0.5, 5.5), (0, maxy)
    _axes(draw, box, xlim, ylim, "积分分位组", "奖金中位数（美元）", [1, 2, 3, 4, 5], np.linspace(0, maxy, 6), lambda v: f"${v/1000:.0f}k")
    cols = [("男子", "TTS", BLUE, -0.20), ("男子", "WTT", ORANGE, -0.07), ("女子", "TTS", PURPLE, 0.07), ("女子", "WTT", GREEN, 0.20)]
    for gender, platform, color, offset in cols:
        d = qdata[(qdata["性别"] == gender) & (qdata["榜单"] == platform)].set_index("积分分位组")
        pts = []
        for i, label in enumerate(groups, 1):
            v = d.loc[label, "奖金中位数_USD"]
            if pd.isna(v):
                continue
            px, py = _map_point(box, i + offset, v, xlim, ylim)
            pts.append((px, py))
            _draw_marker(draw, px, py, color, hollow=(gender == "女子"), shape="circle" if platform == "TTS" else "square", size=7)
        if len(pts) > 1:
            draw.line(pts, fill=color, width=3)
    legend = [("男子TTS", BLUE, "circle"), ("男子WTT", ORANGE, "square"), ("女子TTS", PURPLE, "circle"), ("女子WTT", GREEN, "square")]
    _draw_series_legend(draw, 330, 1090, legend)
    _save_png(im, output)


def _plot_concentration(conc: pd.DataFrame, output: Path):
    im, draw = _canvas("分性别共同样本奖金集中度")
    boxes = [(250, 180, 970, 980), (1080, 180, 1800, 980)]
    k_values = [1, 3, 5, 10, 20, 50]
    xlim, ylim = (0, 55), (0, 1.05)
    for gender, box in zip(["男子", "女子"], boxes):
        _axes(draw, box, xlim, ylim, "前K名", "奖金占性别样本总额", k_values, [0, .2, .4, .6, .8, 1.0], lambda v: f"{v:.0%}")
        draw.text((box[0], box[1] - 38), gender, font=_font(27), fill=INK)
        for label, color, marker_shape in [("奖金榜样本", BLUE, "circle"), ("TTS", ORANGE, "square"), ("WTT", GREEN, "triangle")]:
            d = conc[(conc["样本"] == gender) & (conc["体系"] == label)]
            pts = []
            for _, r in d.sort_values("K").iterrows():
                px, py = _map_point(box, r["K"], r["占对应样本奖金总额"], xlim, ylim)
                pts.append((px, py))
                _draw_marker(draw, px, py, color, shape=marker_shape, size=8)
            if len(pts) > 1:
                draw.line(pts, fill=color, width=4)
    _draw_series_legend(draw, 380, 1090, [("奖金榜样本", BLUE, "circle"), ("TTS", ORANGE, "square"), ("WTT", GREEN, "triangle")])
    _save_png(im, output)


def _plot_rank_difference(data: pd.DataFrame, output: Path):
    d = data.copy()
    d["AB差"] = (d["tts_rank_sample"] - d["wtt_rank_sample"]).abs()
    d = d.sort_values("AB差", ascending=False).head(20).sort_values("AB差")
    im, draw = _canvas("TTS与WTT样本内名次差异较大的运动员", width=2200, height=1450)
    left, right, top, bottom = 620, 2040, 180, 1210
    maxv = max(1, float(d["AB差"].max()))
    for i, (_, r) in enumerate(d.iterrows()):
        y = top + i * (bottom - top) / len(d)
        draw.text((left - 20, y), r["name"], font=_font(19), fill=INK, anchor="rm")
        width = (r["AB差"] / maxv) * (right - left - 80)
        draw.rectangle((left, y - 13, left + width, y + 13), fill=BLUE if r["gender"] == "男子" else PURPLE)
        draw.text((left + width + 10, y), f"{r['AB差']:g}", font=_font(18), fill=INK, anchor="lm")
    draw.line((left, top - 20, left, bottom + 10), fill=INK, width=2)
    draw.text(((left + right) / 2, 1320), "|TTS样本内名次 − WTT样本内名次|", font=_font(24), fill=INK, anchor="mm")
    _save_png(im, output)


def _plot_individual(data: pd.DataFrame, output: Path):
    im, draw = _canvas("两套排名相对奖金榜的个体偏差")
    box = (260, 170, 1770, 980)
    vals = np.concatenate([data["D_TTS"].to_numpy(float), data["D_WTT"].to_numpy(float)])
    bound = max(12, float(np.max(np.abs(vals))) + 2)
    xlim = (-bound, bound)
    ylim = (-bound, bound)
    _axes(draw, box, xlim, ylim, "D_TTS = TTS名次 − 奖金名次", "D_WTT = WTT名次 − 奖金名次")
    x0, y0 = _map_point(box, -bound, -bound, xlim, ylim)
    x1, y1 = _map_point(box, bound, bound, xlim, ylim)
    draw.line((x0, y0, x1, y1), fill=MUTED, width=3)
    xm0, ym0 = _map_point(box, -bound, bound, xlim, ylim)
    xm1, ym1 = _map_point(box, bound, -bound, xlim, ylim)
    draw.line((xm0, ym0, xm1, ym1), fill=MUTED, width=3)
    xzero_bottom = _map_point(box, 0, -bound, xlim, ylim)
    xzero_top = _map_point(box, 0, bound, xlim, ylim)
    yzero_left = _map_point(box, -bound, 0, xlim, ylim)
    yzero_right = _map_point(box, bound, 0, xlim, ylim)
    draw.line((*xzero_bottom, *xzero_top), fill=GRID, width=2)
    draw.line((*yzero_left, *yzero_right), fill=GRID, width=2)
    rank = data.assign(score=data[["abs_D_TTS", "abs_D_WTT"]].max(axis=1)).sort_values("score", ascending=False).head(12)
    for _, r in data.iterrows():
        x, y = _map_point(box, r["D_TTS"], r["D_WTT"], xlim, ylim)
        _draw_marker(draw, x, y, BLUE if r["gender"] == "男子" else PURPLE, hollow=(r["gender"] == "女子"), size=7)
    for _, r in rank.iterrows():
        x, y = _map_point(box, r["D_TTS"], r["D_WTT"], xlim, ylim)
        draw.text((x + 8, y - 8), r["name"], font=_font(16), fill=INK)
    draw.text((980, 1080), "D>0表示世界排名名次数字更大；对角线表示两榜绝对偏差相同", font=_font(21), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _plot_bootstrap(boot: pd.DataFrame, output: Path):
    im, draw = _canvas("配对Bootstrap：TTS减WTT相关系数差及95%区间")
    box = (400, 180, 1800, 980)
    xlim, ylim = (-0.8, 0.8), (0, 6)
    _axes(draw, box, xlim, ylim, "相关系数差（TTS−WTT）", "样本与指标", [-.8,-.6,-.4,-.2,0,.2,.4,.6,.8], [1,2,3,4,5,6], lambda v: ["总体 Spearman","总体 Kendall","男子 Spearman","男子 Kendall","女子 Spearman","女子 Kendall"][6-int(v)])
    draw.line((_map_point(box, 0, 0.5, xlim, ylim), _map_point(box, 0, 6.5, xlim, ylim)), fill=INK, width=3)
    for yi, (_, r) in enumerate(boot.iterrows(), start=1):
        y = 7 - yi
        lo, hi = r["95%CI下限"], r["95%CI上限"]
        color = BLUE if "Spearman" in r["比较指标"] else ORANGE
        p1 = _map_point(box, lo, y, xlim, ylim)
        p2 = _map_point(box, hi, y, xlim, ylim)
        pm = _map_point(box, r["Δ估计值"], y, xlim, ylim)
        draw.line((p1[0], pm[1], p2[0], pm[1]), fill=color, width=6)
        draw.ellipse((pm[0]-9, pm[1]-9, pm[0]+9, pm[1]+9), fill=color)
    _save_png(im, output)


def _plot_score_distributions(data: pd.DataFrame, output: Path):
    im, draw = _canvas("TTS与WTT积分的性别内标准分布")
    panels = [("TTS", "tts_points", BLUE), ("WTT", "wtt_points", ORANGE)]
    boxes = [(230, 180, 970, 980), (1080, 180, 1820, 980)]
    bins = np.linspace(-3, 3, 13)
    for platform, col, color in panels:
        z = data.copy()
        z["z"] = z.groupby("gender")[col].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
        values = z["z"].to_numpy(float)
        counts, edges = np.histogram(values, bins=bins)
        box = boxes[0] if platform == "TTS" else boxes[1]
        peak = max(1, int(counts.max()))
        _axes(draw, box, (-3, 3), (0, peak * 1.15), "性别内Z分数", "运动员人数", [-3,-2,-1,0,1,2,3], list(range(0,peak+1,max(1,peak//4))))
        for c, lo, hi in zip(counts, edges[:-1], edges[1:]):
            x1, y1 = _map_point(box, lo, 0, (-3,3), (0,peak*1.15))
            x2, y2 = _map_point(box, hi, c, (-3,3), (0,peak*1.15))
            draw.rectangle((x1+2, y2, x2-2, y1), fill=color, outline=WHITE)
        draw.text((box[0], box[1]-40), platform, font=_font(26), fill=color)
    draw.text((1000, 1090), "为比较分布形状，Z分数在各性别内部计算；原始积分仍保存在主数据表。", font=_font(22), fill=MUTED, anchor="mm")
    _save_png(im, output)


def _make_figures(data, corr, topk, qdata, conc, boot):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    paths = {}
    tasks = [
        ("01_points_vs_prize.png", lambda p: _plot_scatter(data, p, "bonus", "奖金金额（美元）", "TTS、WTT积分与奖金金额")),
        ("02_points_vs_log_prize.png", lambda p: _plot_scatter(data, p, "log_bonus", "ln(1+奖金金额)", "TTS、WTT积分与对数奖金金额")),
        ("03_correlations.png", lambda p: _plot_correlations(corr, p)),
        ("04_regression_lowess.png", lambda p: _plot_regression(data, p)),
        ("05_top_k_overlap.png", lambda p: _plot_topk(topk, p)),
        ("06_tts_quantiles.png", lambda p: _plot_quantile(data, qdata, p, "TTS")),
        ("07_wtt_quantiles.png", lambda p: _plot_quantile(data, qdata, p, "WTT")),
        ("08_quantile_median_compare.png", lambda p: _plot_quantile_compare(qdata, p)),
        ("09_prize_concentration.png", lambda p: _plot_concentration(conc, p)),
        ("10_ranking_difference.png", lambda p: _plot_rank_difference(data, p)),
        ("11_individual_deviation.png", lambda p: _plot_individual(data, p)),
        ("12_bootstrap_intervals.png", lambda p: _plot_bootstrap(boot, p)),
        ("13_score_distributions.png", lambda p: _plot_score_distributions(data, p)),
    ]
    for name, make in tasks:
        p = FIG_DIR / name
        make(p)
        paths[name] = str(p)
    return paths



def main():
    global FIG_DIR, FONT_FILE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Authorized stage-one workbook")
    parser.add_argument("destination", type=Path, help="New, private output directory")
    parser.add_argument("--font", type=Path, help="CJK font file for optional Chinese charts")
    args = parser.parse_args()
    folder = args.destination
    if folder.exists():
        parser.error("Choose a new output directory.")
    if args.font and not args.font.is_file():
        parser.error("Choose an existing CJK font file.")
    data, meta = _load_master(args.workbook)
    folder.mkdir(parents=True, exist_ok=False)
    summary, fields, ties = _build_quality(data, meta)
    corr, _ = _correlation_analysis(data)
    models, cv = _regression_analysis(data)
    top = _topk_analysis(data)
    groups = _quantile_analysis(data)
    shares = _concentration_analysis(data)
    individual, counts = _individual_analysis(data)
    scores, descriptions, gaps = _ranking_comparison(data, top)
    boot, draws, _ = _bootstrap_analysis(data)
    sensitivity = _sensitivity_analysis(data)
    results = {
        "matched": data, "mapping": _name_mapping(data), "checks":summary,
        "fields":fields, "ties":ties, "correlation":corr, "models":models,
        "cv":cv, "top_k":top, "quantiles":groups, "concentration":shares,
        "individual":individual, "counts":counts, "score_comparison":scores,
        "score_description":descriptions, "gaps":gaps, "bootstrap":boot,
        "draws":draws, "sensitivity":sensitivity,
    }
    for name, table in results.items():
        safe = table.copy()
        for col in safe.select_dtypes(include=["object","string"]):
            safe[col] = safe[col].map(lambda v: chr(39)+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v)
        safe.to_csv(folder/(name+".csv"), index=False, encoding="utf-8-sig")
    if args.font:
        FONT_FILE = str(args.font)
        FIG_DIR = folder/"figures"
        _make_figures(data, corr, top, groups, shares, boot)
    print(f"Recomputed {len(results)} private tables for {len(data)} athletes.")
    print(cv.to_string(index=False))
    print(boot.to_string(index=False))


if __name__ == "__main__":
    main()
