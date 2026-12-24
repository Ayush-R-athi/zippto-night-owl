"""Read only the approved, rounded tables in the bundled public report."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


REPORT = Path(__file__).resolve().parent / "docs" / "PUBLIC_ANALYSIS_REPORT.md"


def sections():
    parts = REPORT.read_text(encoding="utf-8").split("\n## ")[1:]
    return dict(part.split("\n", 1) for part in parts)


def table(section):
    lines = [line.strip("|").split("|") for line in section.splitlines()
             if line.startswith("|")]
    header, _, *rows = [[cell.strip() for cell in line] for line in lines]
    return pd.DataFrame(rows, columns=header)


def chart(frame, metric):
    label = frame.columns[0]
    money = "₹" in frame[metric].iloc[0]
    values = frame[metric].str.replace(r"[₹,]", "", regex=True).str.replace("−", "-")
    data = frame.assign(value=values.astype(float))
    unit = " (INR)" if money else ""
    bars = alt.Chart(data).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X(field=label, type="nominal", sort=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("value:Q", title=metric + unit),
        color=alt.condition("datum.value < 0", alt.value("#AD3245"), alt.value("#2458AF")),
        tooltip=[alt.Tooltip(field=c, type="nominal") for c in frame.columns],
    )
    st.altair_chart(bars.properties(height=270), width="stretch")


def main():
    st.set_page_config(page_title="Zippto | Night Owl", layout="wide")
    doc = sections()
    st.title("Zippto · Night Owl")
    st.caption("28 September–22 November 2026 · IST · INR · Aggregate snapshot")
    view = st.radio("Analysis", ["Overview", "Cities", "Hours", "Free delivery", "Twelve KPI answers"],
                    horizontal=True)
    if view == "Overview":
        st.markdown(doc["Decision"])
        left, right = st.columns(2)
        left.markdown(doc["Actions and limits"])
        right.markdown(doc["Free delivery"])
    else:
        if view in ("Cities", "Hours"):
            frame = table(doc[view])
            choice = st.selectbox("Measure", list(frame.columns[1:]))
            chart(frame, choice)
        st.markdown(doc[view])


if __name__ == "__main__":
    main()
