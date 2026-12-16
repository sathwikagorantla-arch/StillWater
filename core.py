"""Data quality checks. No Streamlit code here, so it can be reused or tested alone."""
from datetime import datetime

import pandas as pd

TYPES = ["text", "number", "date", "email"]
EMAIL = r"[^@\s]+@[^@\s]+\.[^@\s]+"


def valid(s: pd.Series, kind: str) -> pd.Series:
    """True where a non-empty value matches the expected type."""
    if kind == "number":
        return pd.to_numeric(s, errors="coerce").notna()
    if kind == "date":
        return pd.to_datetime(s, errors="coerce", format="ISO8601", utc=True).notna()
    if kind == "email":
        return s.str.fullmatch(EMAIL)
    return pd.Series(True, index=s.index)


def guess_type(s: pd.Series) -> str:
    s = s[s != ""]
    for kind in TYPES[1:]:
        if len(s) and valid(s, kind).mean() > 0.8:
            return kind
    return "text"


def default_rules(df: pd.DataFrame) -> list[dict]:
    return [{"column": c, "type": guess_type(df[c]), "required": True,
             "unique": c.lower() == "id" or c.lower().endswith("_id"),
             "min": None, "max": None, "allowed": ""} for c in df.columns]


def run_checks(df, rules, settings, previous=None) -> dict:
    """Return score, issues and column profile for one dataset run."""
    issues, profile = [], []
    checks = fails = penalty = 0
    rows = len(df)

    def add(severity, title, affected):
        issues.append({"severity": severity, "issue": title, "affected": int(affected)})

    def test(column, bad, severity, title):
        nonlocal checks, fails
        checks += rows
        fails += int(bad)
        if bad:
            add(severity, f"{column}: {title}", bad)

    by_name = {r["column"]: r for r in rules}
    for c in df.columns:
        s = df[c]
        filled = s[s != ""]
        r = by_name.get(c, {"type": "text"})
        if r.get("required"):
            test(c, rows - len(filled), "High", "missing values")
        if r.get("unique"):
            test(c, filled.duplicated().sum(), "High", "duplicate values")
        kind = r.get("type") or "text"
        if kind != "text":
            test(c, (~valid(filled, kind)).sum(), "Medium", f"not a valid {kind}")
        nums = pd.to_numeric(filled, errors="coerce").dropna()
        low, high = r.get("min"), r.get("max")
        if pd.notna(low) or pd.notna(high):
            outside = pd.Series(False, index=nums.index)
            if pd.notna(low):
                outside |= nums < low
            if pd.notna(high):
                outside |= nums > high
            test(c, outside.sum(), "Medium", "outside the allowed range")
        allowed = [a.strip() for a in str(r.get("allowed") or "").split(",") if a.strip()]
        if allowed:
            test(c, (~filled.isin(allowed)).sum(), "Medium", "unexpected category")
        outliers = 0
        if kind == "number" and len(nums):
            q1, q3 = nums.quantile([0.25, 0.75])
            gap = 3 * (q3 - q1)
            if gap:
                outliers = int(((nums < q1 - gap) | (nums > q3 + gap)).sum())
            if outliers:
                add("Low", f"{c}: unusual outliers", outliers)
        profile.append({"column": c, "filled %": round(100 * len(filled) / rows, 1),
                        "distinct": int(filled.nunique()), "outliers": outliers,
                        "example": filled.iloc[0] if len(filled) else ""})

    checks += rows
    duplicated = int(df.duplicated().sum())
    fails += duplicated
    if duplicated:
        add("Medium", "Fully duplicated rows", duplicated)

    if previous:
        gone = [c for c in previous["columns"] if c not in df.columns]
        new = [c for c in df.columns if c not in previous["columns"]]
        if gone:
            add("High", "Schema drift, columns removed: " + ", ".join(gone), len(gone))
            penalty += 15
        if new:
            add("Low", "Schema drift, columns added: " + ", ".join(new), len(new))
        change = 100 * (rows - previous["rows"]) / previous["rows"]
        if abs(change) > settings["drop"]:
            add("High", f"Row count changed {change:.0f}% since last run", abs(rows - previous["rows"]))
            penalty += 10

    fresh = settings.get("fresh")
    if fresh in df.columns:
        dates = pd.to_datetime(df[fresh], errors="coerce", format="ISO8601", utc=True).dropna()
        age = (pd.Timestamp.now(tz="UTC") - dates.max()).days if len(dates) else None
        if age is None or age > settings["age"]:
            add("High", "No readable dates for freshness" if age is None
                else f"Stale data: newest record is {age} days old", 1)
            penalty += 10

    score = max(0, round(100 * (1 - fails / max(checks, 1)) - penalty))
    return {"at": datetime.now().strftime("%d %b %Y, %H:%M:%S"), "score": score, "rows": rows,
            "columns": list(df.columns), "issues": issues, "profile": profile}
