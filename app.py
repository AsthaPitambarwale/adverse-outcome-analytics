"""ED dashboard in a light admin-template style. Every number comes from cleaned_ed_data.csv."""
import html

import plotly.graph_objects as go
import streamlit as st

import analytics as A

st.set_page_config(page_title="ED Dashboard", page_icon="🩺", layout="wide")

INK, MUTED = "#1b2433", "#8a93a6"
PINK, TEAL, LIME, ORANGE, YELLOW, BLUE = "#f3a8a8", "#94d8cc", "#d3eeaf", "#f5a623", "#fcd98c", "#8fc3ee"
TRIAGE_PASTEL = {1: "#f0a0a0", 2: "#f7bf94", 3: "#f5df96", 4: "#a6dcc6", 5: "#a3cdf0"}
PILL = {"bad": ("#fde7e7", "#d64545"), "good": ("#e2f7ec", "#1e9e5a"),
        "warn": ("#fff3dc", "#b97a00"), "info": ("#e6f0fd", "#2468d6")}
PAGES = ["Dashboard", "Hospitals", "Clinical", "Encounter lookup"]

CSS = """
<style>
#MainMenu, footer, header {visibility: hidden;}
.stApp {background: #f4f6fb;}
.block-container {padding: 1.2rem 2rem 2.4rem; max-width: 1480px; background: transparent;}
.ptitle {font-size: 1.6rem; font-weight: 700; color: #1b2433; margin: 0 0 14px; padding: 0;}
label, [data-testid='stWidgetLabel'] p {color: #3b4658 !important; font-weight: 500;}
[data-baseweb='select'] > div, [data-baseweb='input'] > div, [data-baseweb='base-input'] {
  background: #ffffff !important; border: 1px solid #dfe4ee !important; color: #1b2433 !important;}
[data-baseweb='select'] span, [data-baseweb='select'] div, input {color: #1b2433 !important;}
input::placeholder {color: #9aa3b5 !important;}
[data-testid='stAlert'] {border-radius: 14px;}
html, body, .stApp {font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; color: #1b2433;}
[data-testid="stSidebar"] {background: #ffffff; border-right: 1px solid #eceff5;}
[data-testid="stSidebar"] > div:first-child {padding-top: 1.2rem;}
.brand {font-size: 1.35rem; font-weight: 800; color: #1b2433; padding: 0 .4rem 1.1rem;}
.brand span {color: #1d6bf3;}
.section {font-size: .72rem; letter-spacing: .08em; color: #a3abbb; font-weight: 600; margin: 1.4rem .4rem .4rem;}
div[role="radiogroup"] {gap: 4px;}
div[role="radiogroup"] > label {width: 100%; border-radius: 12px; padding: 11px 16px; margin: 0;
  cursor: pointer; transition: background .15s;}
div[role="radiogroup"] > label:hover {background: #f2f5fb;}
div[role="radiogroup"] > label > div:first-child {display: none;}
div[role="radiogroup"] > label p {font-size: .96rem; font-weight: 500; color: #4b5568; margin: 0;}
div[role="radiogroup"] > label:has(input:checked) {background: linear-gradient(90deg, #1d6bf3, #4a8df6);
  box-shadow: 0 6px 16px rgba(29,107,243,.28);}
div[role="radiogroup"] > label:has(input:checked) p {color: #fff; font-weight: 600;}
[data-testid="stVerticalBlockBorderWrapper"] {background: #ffffff; border-radius: 18px !important;
  border: none !important; box-shadow: 0 2px 14px rgba(30,40,70,.06); padding: 4px 6px;}
.ctitle {font-size: 1.12rem; font-weight: 600; color: #1b2433; margin: 6px 0 2px;}
.csub {font-size: .85rem; color: #8a93a6; margin-bottom: 8px;}
.bignum {font-size: 2.3rem; font-weight: 700; color: #1b2433; line-height: 1.1;}
.tile {border-radius: 16px; padding: 16px 18px; min-height: 104px;}
.tile .l {font-size: .92rem; color: #3b4658; font-weight: 500;}
.tile .v {font-size: 1.7rem; font-weight: 700; color: #1b2433; margin-top: 6px;}
.tile .s {font-size: .8rem; color: #5f6878; margin-top: 2px;}
.pill {display: inline-block; border-radius: 999px; padding: 3px 11px; font-size: .78rem; font-weight: 600;}
.delta {display: inline-block; border-radius: 999px; padding: 3px 10px; font-size: .8rem; font-weight: 600; margin-left: 8px; vertical-align: middle;}
table.t {width: 100%; border-collapse: collapse; font-size: .9rem;}
table.t th {text-align: left; color: #8a93a6; font-weight: 600; padding: 10px 8px; border-bottom: 1px solid #eef1f6; white-space: nowrap;}
table.t td {padding: 12px 8px; border-bottom: 1px solid #f3f5f9; color: #1b2433; white-space: nowrap;}
table.t tr:hover td {background: #fafbfd;}
.kv {display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f1f3f8; font-size: .94rem;}
.kv span {color: #7a8496;}
.kv b {font-weight: 500; color: #1b2433;}
.summary {color: #5f6878; font-size: .92rem; line-height: 1.55; margin-top: 12px;}
.footer {color: #a3abbb; font-size: .78rem; margin-top: 10px;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------------------------------------- helpers
def esc(v):
    return html.escape(str(v))


def pill(text, kind):
    bg, fg = PILL[kind]
    return f'<span class="pill" style="background:{bg};color:{fg}">{esc(text)}</span>'


def delta_badge(value, base, unit="pts"):
    d = value - base
    kind = "bad" if d > 0 else "good"
    arrow = "↑" if d > 0 else "↓"
    return f'<span class="delta" style="background:{PILL[kind][0]};color:{PILL[kind][1]}">{arrow} {d:+.1f} {unit} vs all</span>'


def tile(label, value, sub, color):
    st.markdown(f'<div class="tile" style="background:{color}"><div class="l">{esc(label)}</div>'
                f'<div class="v">{esc(value)}</div><div class="s">{esc(sub)}</div></div>', unsafe_allow_html=True)


def minutes(m):
    m = int(m)
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def chart(fig, height=300):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=8, r=8, t=8, b=8), showlegend=False,
                      font=dict(family="Inter, Segoe UI, sans-serif", color=INK, size=12))
    fig.update_xaxes(showgrid=False, linecolor="#eef1f6", zeroline=False, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor="#eef1f6", zeroline=False, tickfont=dict(color=MUTED))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def table_html(headers, rows):
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="t"><tr>{head}</tr>{body}</table>'


@st.cache_data
def get_data(path):
    return A.load(path)


# ----------------------------------------------------------- data
path = A.find_data()
if path is None:
    st.error("Dataset not found. Put cleaned_ed_data.csv (or reduced_data.csv) next to app.py.")
    st.stop()
try:
    data = get_data(str(path))
except ValueError as e:
    st.error(str(e))
    st.stop()

HOSP = sorted(data["hospital_type"].unique())
GEN = sorted(data["gender"].unique())
AGES = [a for a in A.AGE_BANDS if a in set(data["age_group"])]
TRI = sorted(int(t) for t in data["triage_level"].unique())

# ----------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown('<div class="brand">✚ ED<span>Analytics</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="section">MENU</div>', unsafe_allow_html=True)
    page = st.radio("Menu", PAGES, label_visibility="collapsed")

    st.markdown('<div class="section">FILTERS</div>', unsafe_allow_html=True)
    hosp_pick = st.selectbox("Hospital type", ["All"] + HOSP)
    gen_pick = st.selectbox("Gender", ["All"] + GEN)
    age_pick = st.selectbox("Age group", ["All"] + AGES)
    tri_pick = st.selectbox("Triage level", ["All"] + [f"Level {t}" for t in TRI])

    st.markdown('<div class="section">PRIVACY</div>', unsafe_allow_html=True)
    show_ids = st.toggle("Show encounter IDs", value=False)
    st.caption(f"{len(data):,} encounters · {path.name}")

hospitals = HOSP if hosp_pick == "All" else [hosp_pick]
genders = GEN if gen_pick == "All" else [gen_pick]
ages = AGES if age_pick == "All" else [age_pick]
triages = TRI if tri_pick == "All" else [int(tri_pick.split()[1])]
view = A.apply_filters(data, hospitals, genders, ages, triages)

if view.empty:
    st.warning("No encounters match these filters. Choose All in the sidebar.")
    st.stop()

k_all, k_sel = A.kpis(data), A.kpis(view)
filtered = len(view) < len(data)


def ident(x):
    return x if show_ids else f"ED •••• {x[-4:]}"


# ----------------------------------------------------------- Dashboard
if page == "Dashboard":
    st.markdown(f'<h1 class="ptitle">Emergency department overview</h1>',
                unsafe_allow_html=True)

    left, right = st.columns([2.1, 1], gap="medium")
    with left:
        with st.container(border=True):
            badge = delta_badge(k_sel["adverse"], k_all["adverse"]) if filtered else ""
            st.markdown(f'<div class="ctitle">Adverse outcome rate</div>'
                        f'<div style="display:flex;align-items:baseline"><div class="bignum">{k_sel["adverse"]:.1f}%</div>{badge}</div>'
                        f'<div class="csub">{k_sel["n"]:,} encounters in the current selection</div>',
                        unsafe_allow_html=True)
            urgent = view["triage_level"].isin([1, 2]).mean() * 100
            c1, c2, c3 = st.columns(3, gap="small")
            with c1:
                tile("Urgent (level 1–2)", f"{urgent:.1f}%", "Share of encounters", "#fbe3e3")
            with c2:
                tile("Readmitted in 30 days", f"{k_sel['readmit']:.1f}%", "Share of encounters", "#d8f3ee")
            with c3:
                tile("Median length of stay", f"{k_sel['median_los']:.1f} h",
                     f"Mean age {k_sel['mean_age']:.0f} yrs", "#e6f5d0")
    with right:
        with st.container(border=True):
            hc = A.hourly_counts(view)
            st.markdown(f'<div class="ctitle">Arrivals</div><div class="bignum">{k_sel["n"]:,}</div>'
                        '<div class="csub">Count by hour of arrival</div>', unsafe_allow_html=True)
            fig = go.Figure(go.Scatter(x=hc.index, y=hc.values, mode="lines", fill="tozeroy",
                                       line=dict(color=ORANGE, width=2.5, shape="spline"),
                                       fillcolor="rgba(245,166,35,.16)",
                                       hovertemplate="%{x}:00 — %{y:,}<extra></extra>"))
            fig.update_xaxes(dtick=4, title=None)
            chart(fig, 170)

    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Encounters by triage level</div>'
                        '<div class="csub">Level 1 is the most urgent</div>', unsafe_allow_html=True)
            tri = A.triage_summary(view)
            fig = go.Figure(go.Pie(
                labels=[f"Level {int(t)}" for t in tri["triage_level"]], values=tri["encounters"],
                hole=0.68, sort=False, textinfo="none",
                marker=dict(colors=[TRIAGE_PASTEL[int(t)] for t in tri["triage_level"]],
                            line=dict(color="#ffffff", width=3)),
                hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>"))
            fig.add_annotation(text=f"<b>{k_sel['n']:,}</b><br><span style='color:{MUTED}'>encounters</span>",
                               showarrow=False, font=dict(size=17, color=INK))
            fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"))
            chart(fig, 330)
    with b:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Arrivals by weekday</div>'
                        '<div class="csub">Encounters per day of the week</div>', unsafe_allow_html=True)
            wd = view.groupby("arrival_day_of_week").size().reindex(A.DAYS).dropna()
            fig = go.Figure(go.Bar(x=[d[:3] for d in wd.index], y=wd.values, marker_color=YELLOW,
                                   text=[f"{v / 1000:.1f}K" for v in wd.values], textposition="outside",
                                   hovertemplate="%{x}: %{y:,}<extra></extra>"))
            fig.update_yaxes(rangemode="tozero", showticklabels=False, showgrid=False)
            chart(fig, 330)

    c, d = st.columns(2, gap="medium")
    with c:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Adverse outcome by age group</div>'
                        '<div class="csub">Percent of encounters in each band</div>', unsafe_allow_html=True)
            ag = view.groupby("age_group")["adverse_outcome"].mean().reindex(A.AGE_BANDS).dropna() * 100
            fig = go.Figure(go.Bar(x=ag.index, y=ag.values, marker_color=PINK,
                                   text=[f"{v:.1f}%" for v in ag.values], textposition="outside"))
            fig.update_yaxes(rangemode="tozero", showticklabels=False, showgrid=False)
            chart(fig, 300)
    with d:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Length of stay by outcome</div>'
                        '<div class="csub">Hours in the department</div>', unsafe_allow_html=True)
            fig = go.Figure()
            for name, color in [("No adverse outcome", TEAL), ("Adverse outcome", PINK)]:
                vals = view.loc[view["outcome"] == name, "los_hours"]
                fig.add_trace(go.Box(y=vals, name=name, marker_color=color, boxpoints=False, line_width=1.5,
                                     fillcolor="rgba(0,0,0,0)"))
            fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.12))
            chart(fig, 300)

    with st.container(border=True):
        st.markdown('<div class="ctitle">Recent encounters</div>'
                    '<div class="csub">First 12 encounters in the selection. Type to search by ID.</div>',
                    unsafe_allow_html=True)
        q = st.text_input("Search encounter ID", placeholder="Search by encounter ID…",
                          label_visibility="collapsed")
        rows_df = view if not q.strip() else view[view["encounter_id"].str.contains(q.strip(), case=False, regex=False)]
        rows = []
        for _, r in rows_df.head(12).iterrows():
            rows.append([
                esc(ident(r["encounter_id"])),
                esc(r["hospital_type"]),
                f"Level {int(r['triage_level'])}",
                esc(f"{r['arrival_day_of_week'][:3]} {int(r['arrival_hour']):02d}:00"),
                esc(minutes(r["ed_los_minutes"])),
                pill("Adverse", "bad") if r["adverse_outcome"] == 1 else pill("No adverse", "good"),
                pill("Yes", "warn") if r["readmission_30d"] == 1 else pill("No", "info"),
                esc(f"{r['age']:.0f}"),
                esc(r["gender"]),
            ])
        if rows:
            st.markdown(table_html(["Encounter", "Hospital", "Triage", "Arrival", "Stay", "Outcome",
                                    "Readmitted 30d", "Age", "Gender"], rows), unsafe_allow_html=True)
        else:
            st.caption("No encounter matches this search.")

# ----------------------------------------------------------- Hospitals
elif page == "Hospitals":
    st.markdown('<h1 class="ptitle">Hospitals and arrival modes</h1>',
                unsafe_allow_html=True)
    h = A.summary_by(view, "hospital_type")
    with st.container(border=True):
        st.markdown('<div class="ctitle">Hospital comparison</div>'
                    '<div class="csub">Rates are percentages of encounters. Small differences may not be meaningful.</div>',
                    unsafe_allow_html=True)
        rows = [[esc(r.hospital_type), f"{r.encounters:,}", f"{r.adverse:.1f}%",
                 f"{r.readmit:.1f}%", f"{r.median_los_h:.2f} h"] for r in h.itertuples()]
        st.markdown(table_html(["Hospital type", "Encounters", "Adverse", "Readmitted 30d", "Median stay"], rows),
                    unsafe_allow_html=True)
    a, b = st.columns(2, gap="medium")
    with a:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Adverse outcome by hospital</div>', unsafe_allow_html=True)
            fig = go.Figure(go.Bar(x=h["adverse"], y=h["hospital_type"], orientation="h", marker_color=TEAL,
                                   text=[f"{v:.1f}%" for v in h["adverse"]], textposition="outside"))
            fig.update_yaxes(autorange="reversed")
            chart(fig, 300)
    with b:
        with st.container(border=True):
            st.markdown('<div class="ctitle">Encounters by arrival mode</div>', unsafe_allow_html=True)
            m = A.summary_by(view, "arrival_mode")
            fig = go.Figure(go.Bar(x=m["encounters"], y=m["arrival_mode"], orientation="h", marker_color=BLUE,
                                   text=[f"{v:,}" for v in m["encounters"]], textposition="outside"))
            fig.update_yaxes(autorange="reversed")
            chart(fig, 300)

# ----------------------------------------------------------- Clinical
elif page == "Clinical":
    st.markdown('<h1 class="ptitle">Clinical measures</h1>',
                unsafe_allow_html=True)
    with st.container(border=True):
        measure = st.selectbox("Measure", list(A.VITALS), format_func=lambda c: A.VITALS[c])
        fig = go.Figure()
        for name, color in [("No adverse outcome", TEAL), ("Adverse outcome", PINK)]:
            vals = view.loc[view["outcome"] == name, measure]
            fig.add_trace(go.Box(y=vals, name=name, marker_color=color, boxpoints=False, line_width=1.5,
                                 fillcolor="rgba(0,0,0,0)"))
        fig.update_yaxes(title=A.VITALS[measure])
        fig.update_layout(legend=dict(orientation="h", y=-0.12))
        chart(fig, 380)
    med = view.groupby("outcome")[measure].median()
    t1, t2, t3 = st.columns(3, gap="medium")
    with t1:
        tile("Median, no adverse outcome", f"{med.get('No adverse outcome', float('nan')):.1f}",
             A.VITALS[measure], "#d8f3ee")
    with t2:
        tile("Median, adverse outcome", f"{med.get('Adverse outcome', float('nan')):.1f}",
             A.VITALS[measure], "#fbe3e3")
    with t3:
        diff = med.get("Adverse outcome", float("nan")) - med.get("No adverse outcome", float("nan"))
        tile("Difference", f"{diff:+.1f}", "Adverse minus no adverse", "#fff3dc")
    st.markdown('<div class="footer">Differences are associations in this dataset, not causes.</div>',
                unsafe_allow_html=True)

# ----------------------------------------------------------- Encounter lookup
elif page == "Encounter lookup":
    st.markdown('<h1 class="ptitle">Encounter lookup</h1>',
                unsafe_allow_html=True)
    q = st.text_input("Encounter ID", placeholder="Paste the full encounter ID")
    if not q.strip():
        st.info("Enter an encounter ID to see its details, vitals, and where it sits among all encounters.")
    else:
        hit = data[data["encounter_id"] == q.strip()]
        if hit.empty:
            st.warning("No encounter with that ID in the dataset.")
        else:
            r = hit.iloc[0]
            t = int(r["triage_level"])
            left, right = st.columns([1, 1.15], gap="medium")
            with left:
                with st.container(border=True):
                    status = pill("Adverse outcome", "bad") if r["adverse_outcome"] == 1 else pill("No adverse outcome", "good")
                    readm = pill("Readmitted in 30 days", "warn") if r["readmission_30d"] == 1 else pill("Not readmitted", "info")
                    st.markdown(f'<div class="ctitle">Level {t} · {esc(r["hospital_type"])}</div>'
                                f'<div style="margin:6px 0 10px">{status} {readm}</div>', unsafe_allow_html=True)
                    for label, value in [
                        ("Arrival", f"{r['arrival_day_of_week']}, {int(r['arrival_hour']):02d}:00"),
                        ("Arrival mode", r["arrival_mode"]),
                        ("Length of stay", minutes(r["ed_los_minutes"])),
                        ("Gender", r["gender"]),
                        ("Age", f"{r['age']:.0f} years"),
                        ("Charlson comorbidity index", f"{int(r['charlson_comorbidity_index'])}"),
                        ("Prior ED visits (12 months)", f"{int(r['prior_ed_visits_12mo'])}"),
                    ]:
                        st.markdown(f'<div class="kv"><span>{esc(label)}</span><b>{esc(value)}</b></div>',
                                    unsafe_allow_html=True)
                    st.markdown(f'<div class="summary">{esc(A.describe(r))}</div>', unsafe_allow_html=True)
            with right:
                with st.container(border=True):
                    st.markdown('<div class="ctitle">Vitals vs all encounters</div>'
                                f'<div class="csub">Percentile among {len(data):,} encounters</div>',
                                unsafe_allow_html=True)
                    prof = A.percentile_profile(data, r)
                    fig = go.Figure(go.Bar(x=list(prof.values()), y=list(prof.keys()), orientation="h",
                                           marker_color=BLUE, text=[f"{v:.0f}th" for v in prof.values()],
                                           textposition="outside"))
                    fig.update_xaxes(range=[0, 118], visible=False)
                    fig.update_yaxes(autorange="reversed")
                    chart(fig, 330)

st.markdown('<div class="footer">Descriptive dashboard for an educational case study. It is not a clinical '
            'decision tool, and associations do not show causation.</div>', unsafe_allow_html=True)
