"""Checks the sums and tries every main control on sample data. Run with: python test_app.py"""
import os
from pathlib import Path

os.environ["SAGA_APP_DEMO"] = "1"
import numpy as np
import pandas as pd
from streamlit.testing.v1 import AppTest

import figures as fg
import settings as S
from data import run_query

HERE = Path(__file__).resolve().parent
for c in [S.ITEM] + ([S.KIND] if S.KIND else []):
    assert c in S.FILTERS, f"{c} has to be in FILTERS too"
raw = run_query("rows", **S.PARAMS)
rows, _ = fg.tidy(raw)
if S.DATE:
    when = pd.to_datetime(raw[S.DATE])
    raw = raw[when.notna() & (when < pd.Timestamp.today().to_period("M").to_timestamp())]
for m in S.MEASURES:
    top = pd.to_numeric(raw[m["add"]]).sum()
    bottom = pd.to_numeric(raw[m["over"]]).sum() if m.get("over") else 1
    if bottom:
        assert np.isclose(fg.value(rows, m), float(top) / float(bottom)), m["name"]
    if not m.get("over"):
        for c in S.FILTERS:
            assert np.isclose(fg.by(rows, c, m).sum(), fg.value(rows, m)), (m["name"], c)


def run(thing):
    at = thing.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def named(items, label):
    return next(x for x in items if x.label == label)


def press(at, start):
    return run(next(b for b in at.button if b.label.startswith(start)).click())


def count(at):
    import re
    return int(re.search(r'id="results"><h2>([\d,]+) ', "".join(m.value for m in at.markdown))[1].replace(",", ""))


at = run(AppTest.from_file(str(HERE / "streamlit_app.py"), default_timeout=120))
assert not at.error, [e.value for e in at.error]
lead = S.MEASURES[0]
if S.DATE:
    span, _ = fg.spans(rows, "This financial year")
    want = rows[rows["period"].isin(span)]
else:
    want = rows
assert count(at) == want[S.ITEM].nunique()
page = "".join(m.value for m in at.markdown)
best = fg.by(want, S.ITEM, lead).sort_values(ascending=lead["good"] == "down").index[0]
assert fg.text(fg.value(want[want[S.ITEM] == best], lead), lead) in page, "the first card doesn't match the data"
if S.KIND:
    for choice in named(at.radio, S.FILTERS[S.KIND]).options:
        run(named(at.radio, S.FILTERS[S.KIND]).set_value(choice))
        if choice != "All":
            assert count(at) == want[want[S.KIND] == choice][S.ITEM].nunique(), choice
    run(named(at.radio, S.FILTERS[S.KIND]).set_value("All"))
if S.DATE:
    for choice in named(at.selectbox, "When").options:
        run(named(at.selectbox, "When").set_value(choice))
    press(at, "Reset search")
for choice in named(at.selectbox, "Sort").options:
    run(named(at.selectbox, "Sort").set_value(choice))
press(at, "See details")
for r in [r for r in at.radio if r.label == "Show over time"]:
    for choice in r.options:
        run(next(x for x in at.radio if x.key == r.key).set_value(choice))
press(at, "← Back")
for label in ("Next", "← Previous"):
    if any(b.label.startswith(label) for b in at.button):
        press(at, label)
run(named(at.text_input, "Name").set_value("zzzz no such name"))
assert count(at) == 0
press(at, "Reset search")
for c in [c for c in S.FILTERS if c not in (S.ITEM, S.KIND)][:3]:   # narrow it down until there may be nothing left
    run(named(at.selectbox, S.FILTERS[c]).set_value(named(at.selectbox, S.FILTERS[c]).options[-1]))
for choice in named(at.radio, "Compare on").options if any(r.label == "Compare on" for r in at.radio) else []:
    run(named(at.radio, "Compare on").set_value(choice))
press(at, "Reset search")
assert count(at) == want[S.ITEM].nunique()
print("All tests passed")
