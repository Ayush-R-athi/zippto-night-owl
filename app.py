"""Display aggregate reports and weekly summaries only."""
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


DATA = REPORT.parents[1] / "analysis"


def explore():
    st.markdown("### Night economics · filter and drill down")
    df = pd.read_csv(DATA / "operations.csv")
    weeks = [d.strftime("%d %b") for d in pd.date_range("2026-09-28", periods=8, freq="7D")]
    left, middle, right = st.columns(3)
    for column, key, title, labels in [
        (left, "city", "City", list(df.city.unique())),
        (middle, "hour", "Hour band · IST", [f"{i:02}:00–{i+1:02}:00" for i in range(4)]),
        (right, "week", "Week starting", weeks),
    ]:
        options = dict(zip(labels, sorted(df[key].unique())))
        selected = column.selectbox(title, ["All", *options])
        if selected != "All":
            df = df[df[key] == options[selected]]
    group = st.selectbox("Break down by", ["Week", "City", "Hour"]).lower()
    costs = st.radio("Store-night allocation", ["Equal hours", "Order share"], horizontal=True)
    df = df.copy()
    df["fixed"] = df["equal_cost" if costs == "Equal hours" else "order_cost"]
    df["total"] = df.variable - df.fixed
    st.caption("Each store-night costs ₹2,300. Select one allocation. A filtered hour carries only "
               "its share. Allocated expense does not measure savings from closure.")
    for col, key, label in zip(st.columns(4), ["deliveries", "variable", "fixed", "total"],
                               ["Deliveries", "Variable contribution", "Fixed expense", "Contribution"]):
        value = df[key].sum()
        col.metric(label, f"{value:,}" if key == "deliveries" else
                   f"{'−' if value < 0 else ''}₹{abs(value):,.2f}")
    out = df.groupby(group, as_index=False).sum(numeric_only=True)
    out["per delivery"] = out.total / out.deliveries
    if group == "hour":
        out[group] = out[group].map(lambda h: f"{h:02}:00–{h+1:02}:00")
    elif group == "week":
        out[group] = out[group].map(lambda w: weeks[w-1])
    st.bar_chart(out, x=group, y="total", x_label=group.title(), y_label="Contribution (INR)",
                 sort=False, color="#2458AF", height=230)
    cols = [group, "deliveries", "total", "per delivery", "variable", "fixed", "gmv",
            "discounts", "merchandise", "fees", "rider", "packaging", "slots", "empty"]
    st.dataframe(out[cols].round(2), hide_index=True, width="stretch")
    st.caption("INR · Total and per delivery include allocated expense. GMV is gross. "
               "Slots count eligible store-hours, including empty ones. Week labels give Monday dates.")


def experiment_view():
    st.markdown("### Weekly night orders per assigned user")
    df = pd.read_csv(DATA / "arms.csv")
    group = st.selectbox("Experiment group", ["Both", "free_delivery", "control"])
    if group != "Both":
        df = df[df.experiment_group == group].copy()
    df["orders per assigned user"] = df.deliveries / df.assigned
    df["variable INR per assigned user"] = df.variable / df.assigned
    st.caption("Week 1 starts 28 September. Each week retains the full assigned denominator, "
               "including users with zero orders. Never sum assignments across weeks.")
    st.line_chart(df, x="week", y="orders per assigned user", color="experiment_group", height=230)
    st.dataframe(df.round(5), hide_index=True, width="stretch")
    st.markdown("#### Full experiment · both groups, all eight weeks")


def main():
    st.set_page_config(page_title="Zippto | Night Owl", layout="wide")
    doc = sections()
    st.title("Zippto · Night Owl")
    st.caption("28 September–22 November 2026 · IST · INR · Aggregate snapshot")
    from assistant_ui import configured_key
    if not configured_key():
        st.link_button("Open the AI-enabled dashboard", "https://zippto-night-owl-preview.streamlit.app/", type="primary")
    view = st.radio("Analysis", ["Overview", "Explore", "Cities", "Hours", "Free delivery", "Twelve KPI answers",
                                 "Bonus Insights"],
                    horizontal=True)
    if view == "Overview":
        st.markdown(doc["Decision"])
        left, right = st.columns(2)
        left.markdown(doc["Actions and limits"])
        right.markdown(doc["Free delivery"])
    elif view == "Bonus Insights":
        from bonus_views import render
        render()
    elif view == "Explore":
        explore()
    else:
        if view == "Free delivery":
            experiment_view()
        if view in ("Cities", "Hours"):
            frame = table(doc[view])
            choice = st.selectbox("Measure", list(frame.columns[1:]))
            chart(frame, choice)
        st.markdown(doc[view])


if __name__ == "__main__":
    main()
