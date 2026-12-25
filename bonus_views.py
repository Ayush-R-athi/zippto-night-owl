"""Bonus views load public aggregates only."""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from ask_data import EXAMPLES, answer

DATA = Path(__file__).parent / 'analysis'


def cohorts():
    df = pd.read_csv(DATA / 'bonus_daytime_cohort.csv')
    st.markdown("### Do night buyers place more daytime orders?")
    name = st.selectbox("Cohort scope", df.scope.unique())
    scope = df[df.scope == name]
    a, b = scope.itertuples(index=False)
    st.markdown(f"**{a.orders_per_customer:.2f} vs {b.orders_per_customer:.2f}** day orders per buyer. "
                f"Night-active minus day-only **{a.orders_per_customer_gap:+.2f}** "
                f"({a.orders_per_customer_relative_pct:+.2f}%). "
                f"95% bootstrap interval for the gap "
                f"[{a.orders_per_customer_gap_low:.2f}, {a.orders_per_customer_gap_high:.2f}].")
    st.caption("All launch buyers count, including those with no daytime orders. "
               "Day-only buyers must have one by definition. No causal inference. "
               "CM is daytime contribution. Tenure 180+ requires signup at least 180 days before launch.")
    st.dataframe(pd.DataFrame([{
        'Cohort': r.cohort, 'Customers': r.customers,
        'Orders / buyer': round(r.orders_per_customer, 3),
        '95% interval': f'{r.orders_low:.3f}–{r.orders_high:.3f}',
        'GMV / buyer (₹)': round(r.gmv_per_customer, 2),
        'Day buyers %': round(r.day_buyer_pct, 2), 'Day AOV (₹)': round(r.aov, 2),
        'CM / buyer (₹)': round(r.cm_per_customer, 2)
    } for r in (a, b)]), hide_index=True, width='stretch')
    st.markdown("#### Day orders per buyer by launch week")
    weekly = pd.DataFrame({'Week': range(1, 9)})
    for _, row in scope.iterrows():
        weekly[row.cohort] = [row[f'week_{i}']/row.customers for i in range(1, 9)]
    st.line_chart(weekly, x='Week', y=['Night-active', 'Day-only'], height=225)
    st.markdown("#### All cities · day orders per buyer")
    cities = df[~df.scope.isin(['Network', 'Tenure 180+'])]
    pivot = cities.pivot(index='scope', columns='cohort', values='orders_per_customer')
    pivot['Gap'] = pivot['Night-active'] - pivot['Day-only']
    st.dataframe(pivot.rename_axis('City').round(3), width='stretch')


def demand():
    df = pd.read_csv(DATA / 'bonus_night_forecast.csv')
    st.markdown("### Four-week night demand · 23 Nov–20 Dec 2026")
    region = st.selectbox("Forecast area", ['Network'] + sorted(set(df.area)-{'Network'}))
    s = df[df.area == region].copy()
    future = s[s.forecast.notna()]
    r = future.iloc[0]
    st.markdown(f"**{r.forecast:,.0f} deliveries per week** · "
                f"planning range {r.low:,.0f}–{r.high:,.0f}. "
                "The last observed week had the lowest network backtest error.")
    st.caption("Eight launch weeks only. The shaded range uses the largest absolute rolling error. "
               "It has no guaranteed coverage. Weekly dates mark Mondays in IST.")
    s['week_start'] = pd.to_datetime(s.week_start).dt.strftime('%d %b')
    x = alt.X('week_start:O', title=None, sort=s.week_start.tolist(), axis=alt.Axis(labelAngle=-40))
    y = alt.Scale(zero=False)
    band = alt.Chart(s[s.forecast.notna()]).mark_area(opacity=.18, color='#008476').encode(
        x=x, y=alt.Y('low:Q', scale=y, title='Night deliveries'), y2='high:Q',
        tooltip=['low', 'high'])
    long = s.rename(columns={'actual':'Actual', 'one_step':'Rolling prediction',
                             'forecast':'Forecast'}).melt('week_start',
                             ['Actual', 'Rolling prediction', 'Forecast'],
                             var_name='Series', value_name='Orders').dropna()
    lines = alt.Chart(long).mark_line(point=True).encode(
        x=x, y=alt.Y('Orders:Q', scale=y, title='Night deliveries'),
        color=alt.Color('Series:N', scale=alt.Scale(domain=['Actual', 'Rolling prediction', 'Forecast'],
                        range=['#2458AF', '#C16A16', '#008476']), legend=alt.Legend(orient='top')),
        tooltip=[alt.Tooltip('week_start:O', title='Week starting'), 'Series', 'Orders'])
    st.altair_chart((band + lines).properties(height=255), width='stretch')
    st.caption("Rolling predictions use one-week leads. Scores below pool ten forecasts "
               "at leads of one to four weeks. MAE is in deliveries. WAPE is total absolute "
               "error divided by total observed demand.")
    st.dataframe(pd.DataFrame([{'Method': m, 'MAE': r[m+'_mae'],
                                'WAPE (%)': round(r[m+'_wape_pct'], 2)}
                               for m in ('Naive', 'Smooth', 'Trend')]), hide_index=True)
    st.markdown("#### Weekly point forecasts · all markets")
    st.dataframe(df.pivot(index='week_start', columns='area', values='forecast').dropna().astype(int),
                 width='stretch')


def chat():
    st.markdown("### Ask-the-Data")
    st.caption("Choose an example or type a supported question below. Each question stands alone. "
               "Use only public topics and omit personal information. No external AI service.")
    choice = st.selectbox('Example question', EXAMPLES)
    example = st.button("Ask example")
    typed = st.chat_input("Ask about deliveries, margin, repeat buyers or the forecast", max_chars=220)
    history = st.session_state.setdefault('bonus_answers', [])
    if example or typed:
        question = choice if example else typed
        reply = answer(question)
        history.append((question if 'Source ·' in reply else 'Unsupported question', reply))
        del history[:-5]
    for question, reply in history:
        st.chat_message('user').text(question)
        st.chat_message('assistant').markdown(reply)


def render():
    st.markdown("## Bonus Insights")
    page = st.radio('Topic', ['Daytime behavior', 'Night forecast', 'Ask-the-Data'], horizontal=True)
    {'Daytime behavior': cohorts, 'Night forecast': demand, 'Ask-the-Data': chat}[page]()
