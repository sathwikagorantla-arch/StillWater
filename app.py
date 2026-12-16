"""Stillwater: a data reliability monitor. Run with: streamlit run app.py"""
import html
import json
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from core import TYPES, default_rules, run_checks

st.set_page_config(page_title="Stillwater", page_icon="🌿", layout="wide")
st.markdown("""<style>
.hero{background:#FBE0EA;border-radius:22px;padding:22px 28px;color:#35305A}
.hero b{font-size:52px;margin-right:18px}
.tile{border-radius:18px;padding:14px 18px;color:#35305A;margin:10px 0}
.tile b{display:block;font-size:30px}
</style>""", unsafe_allow_html=True)

datasets = st.session_state.setdefault("datasets", {})


def read_csv(source) -> pd.DataFrame:
    return pd.read_csv(source, dtype=str, keep_default_na=False, sep=None,
                       engine="python", encoding="utf-8-sig")


def check(name: str, df: pd.DataFrame, fresh: str = ""):
    if df.empty:
        st.error("The file needs a header row and at least one data row.")
        return
    d = datasets.setdefault(name, {"rules": [], "runs": [], "ack": [],
                                   "settings": {"target": 90, "drop": 20, "age": 7, "fresh": fresh}})
    known = {r["column"] for r in d["rules"]}
    d["rules"] += [r for r in default_rules(df) if r["column"] not in known]
    d["data"] = df
    previous = d["runs"][-1] if d["runs"] else None
    d["runs"] = (d["runs"] + [run_checks(df, d["rules"], d["settings"], previous)])[-30:]
    d["ack"] = [a for a in d["ack"] if a in [i["issue"] for i in d["runs"][-1]["issues"]]]
    if st.session_state.get("current") != name:
        st.session_state["current"] = name


def sample(bad: bool) -> pd.DataFrame:
    rows = []
    for i in range(45 if bad else 60):
        rows.append({
            "order_id": str(1006 if bad and i == 7 else 1000 + i),
            "email": "" if bad and i % 11 == 3 else "wrong-email" if bad and i == 5 else f"user{i}@example.com",
            "amount": str(99999 if bad and i == 9 else 20 + i * 3 % 50),
            "status": ["paid", "shipped", "pending"][i % 3],
            "order_date": str(date.today() - timedelta(days=i % 5)),
        })
    return pd.DataFrame(rows)


with st.sidebar:
    st.title("🌿 Stillwater")
    upload = st.file_uploader("CSV or TSV file", type=["csv", "tsv", "txt"])
    name = st.text_input("Dataset name", value=upload.name.rsplit(".", 1)[0] if upload else "",
                         help="Reuse a name to track changes over time.")
    if st.button("Run checks", type="primary", disabled=not upload):
        try:
            check(name.strip() or "dataset", read_csv(upload))
        except Exception as error:
            st.error(f"Could not read that file: {error}")
    if st.button("Try sample data"):
        datasets.pop("sample_orders", None)
        check("sample_orders", sample(False), "order_date")
        check("sample_orders", sample(True))
    if datasets:
        st.selectbox("Viewing", list(datasets), key="current")

    with st.expander("Backup and restore"):
        backup = {n: {k: v for k, v in d.items() if k != "data"} for n, d in datasets.items()}
        st.download_button("Download history", json.dumps(backup, default=str),
                           "stillwater_history.json", "application/json")
        saved = st.file_uploader("Restore history", type="json")
        if saved and st.button("Restore"):
            try:
                loaded = json.load(saved)
                assert all({"rules", "runs", "ack", "settings"} <= set(d) for d in loaded.values())
                datasets.update(loaded)
                st.rerun()
            except (ValueError, AssertionError, AttributeError, TypeError):
                st.error("That is not a Stillwater history file.")

if not datasets:
    st.title("Know whether your data can be trusted")
    st.markdown("Stillwater checks your CSV files for problems before they reach a report or a customer. "
                "Each run gives a **health score out of 100** and lists what needs fixing.")
    st.subheader("How to use it")
    steps = [("1. Add a file", "Upload a CSV or TSV in the sidebar and give it a dataset name.", "#FFE3D3"),
             ("2. Run checks", "Press Run checks to see the score, issues and a profile of each column.", "#E6E0FA"),
             ("3. Tune and repeat", "Adjust the Rules tab, then upload newer files under the same name to track changes.", "#D8F1E4")]
    for col, (title, text, colour) in zip(st.columns(3), steps):
        col.markdown(f'<div class="tile" style="background:{colour};min-height:150px"><h4>{title}</h4>{text}</div>',
                     unsafe_allow_html=True)
    st.subheader("What it checks")
    st.markdown("""
- **Completeness and duplicates:** missing values, repeated IDs and repeated rows
- **Validity:** wrong types, out-of-range numbers, unexpected categories and outliers
- **Changes over time:** added or removed columns, sudden row count changes and stale dates
""")
    st.info("New here? Press **Try sample data** in the sidebar. History is cleared when you refresh, "
            "so use **Backup and restore** to keep it.")
    st.stop()

current = st.session_state.get("current") or next(iter(datasets))
d = datasets[current]
run = d["runs"][-1]
target = d["settings"]["target"]
state = "healthy" if run["score"] >= target else "worth a look" if run["score"] >= target - 15 else "unreliable right now"
st.markdown(f'<div class="hero"><b>{int(run["score"])}</b>{html.escape(current)} is {state}. '
            f'Target {target}. Last checked {html.escape(str(run["at"]))}.</div>', unsafe_allow_html=True)

passed = sum(r["score"] >= target for r in d["runs"])
tiles = [("Rows", run["rows"], "#D9D0FA"), ("Columns", len(run["columns"]), "#FFDFCC"),
         ("Open issues", len(run["issues"]) - len(d["ack"]), "#F9D3DE"),
         ("Runs passed", f'{passed}/{len(d["runs"])}', "#CDEEDD")]
for col, (label, value, colour) in zip(st.columns(4), tiles):
    col.markdown(f'<div class="tile" style="background:{colour}">{label}<b>{int(value) if isinstance(value, int) else html.escape(str(value))}</b></div>',
                 unsafe_allow_html=True)

trend, issues, columns, rules, history = st.tabs(["Trend", "Issues", "Columns", "Rules", "History"])

with trend:
    st.line_chart(pd.DataFrame({"score": [r["score"] for r in d["runs"]]},
                               index=range(1, len(d["runs"]) + 1)), color="#B4487A")

with issues:
    if not run["issues"]:
        st.success("Every check passed.")
    else:
        table = pd.DataFrame(run["issues"])
        table["acknowledged"] = table["issue"].isin(d["ack"])
        edited = st.data_editor(table, hide_index=True, disabled=["severity", "issue", "affected"],
                                key=f"ack-{current}-{run['at']}")
        ticked = edited.loc[edited["acknowledged"], "issue"].tolist()
        if ticked != d["ack"]:
            d["ack"] = ticked
            st.rerun()
        st.download_button("Download issue report", edited.to_csv(index=False), f"{current}_issues.csv", "text/csv")

with columns:
    st.dataframe(pd.DataFrame(run["profile"]), hide_index=True)

with rules:
    with st.form(f"rules-{current}"):
        frame = pd.DataFrame(d["rules"]).astype({"min": float, "max": float})
        new_rules = st.data_editor(frame, hide_index=True, disabled=["column"], column_config={
            "type": st.column_config.SelectboxColumn(options=TYPES, required=True),
            "allowed": st.column_config.TextColumn("allowed (comma separated)")})
        s = d["settings"]
        a, b, c, e = st.columns(4)
        goal = a.number_input("Target score", 0, 100, s["target"])
        drop = b.number_input("Row change alert (%)", 1, 1000, s["drop"])
        options = [""] + run["columns"]
        fresh = c.selectbox("Freshness date column", options,
                            index=options.index(s["fresh"]) if s["fresh"] in options else 0)
        age = e.number_input("Max age (days)", 0, 3650, s["age"])
        if st.form_submit_button("Save rules", type="primary"):
            d["rules"] = new_rules.to_dict("records")
            d["settings"] = {"target": goal, "drop": drop, "fresh": fresh, "age": age}
            if "data" in d:
                check(current, d["data"])
                st.rerun()
            st.info("Saved. Upload the file again to apply these rules.")

with history:
    st.dataframe(pd.DataFrame([{"when": r["at"], "score": r["score"], "rows": r["rows"],
                                "issues": len(r["issues"])} for r in reversed(d["runs"])]), hide_index=True)
    if st.checkbox("I want to delete this dataset") and st.button("Delete dataset"):
        del datasets[current]
        del st.session_state["current"]
        st.rerun()
