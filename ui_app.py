"""Flowfin portfolio dashboard."""
from html import escape

import pandas as pd
import streamlit as st

from src.model.score import MODEL
from src.portfolio import BANDS, SAMPLE, assess, load_model, read_batch, scoring_mode

st.set_page_config(page_title="Flowfin | Credit portfolio", layout="wide", page_icon="◈")
st.markdown("""<style>
.block-container{max-width:1240px;padding-top:2.5rem}
.brand{font:700 1.35rem 'Inter',sans-serif;letter-spacing:-.05em;color:#124d45}
.brand span{color:#718077;font:500 .8rem 'Inter',sans-serif;letter-spacing:.06em;margin-left:1.3rem}
.hero{background:linear-gradient(114deg,#103a35,#19574b);color:#fff;padding:clamp(1.4rem,4vw,3rem);border-radius:20px;margin:1rem 0 1.6rem;display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap}
.hero h1{font:normal clamp(2.6rem,6vw,4.6rem) Georgia,serif;letter-spacing:-.055em;color:#fff;margin:0;padding:0}
.hero p{color:#d2e7d8;margin:.6rem 0 0}.hero strong{font:normal 3.4rem Georgia,serif;color:#d5ed9a}
div[data-testid="stMetric"]{background:white;border:1px solid #dce2d9;border-radius:14px;padding:1rem}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="brand">◈ Flowfin <span>CREDIT ANALYTICS</span></div>', unsafe_allow_html=True)


def build(files, source):
    data = read_batch(files)
    model = load_model()
    return data, assess(data, model), source, scoring_mode(model)


@st.cache_data(show_spinner=False)
def demo(model_signature):
    with SAMPLE.open("rb") as stream:
        return build([(SAMPLE.name, stream)], "Sample portfolio")


if "portfolio" not in st.session_state:
    st.session_state.portfolio = demo(MODEL.stat().st_mtime_ns if MODEL.exists() else 0)
with st.expander("Import transaction files", expanded=False):
    st.write("Drop one or more CSV statements. Include type, amount and balance. Add user_id for multi-borrower files.")
    st.caption("Use oldest-first row order. Files for the same borrower are joined in selection order.")
    st.download_button("Download CSV template", "user_id,type,amount,balance\nA001,credit,1200,1500\nA001,debit,85,1415\n",
                       "transactions-template.csv", "text/csv")
    files = st.file_uploader("Transaction CSVs", type="csv", accept_multiple_files=True)
    if st.button("Import and score", type="primary", disabled=not files):
        try:
            with st.spinner("Validating statements and scoring borrowers…"):
                for f in files:
                    f.seek(0)
                new = build([(f.name, f) for f in files], f"Imported portfolio · {len(files)} file(s)")
                st.session_state.portfolio = new
            st.success(f"Imported {len(new[0]):,} transactions.")
        except ValueError as exc:
            st.error(str(exc))

data, rows, source, method = st.session_state.portfolio
table = pd.DataFrame(rows).drop(columns="components")
median = table.credit_score.median()
st.markdown(f'<section class="hero"><div><h1>Credit portfolio</h1><p>{escape(source)} &nbsp; / &nbsp; {escape(method)}</p></div><div><strong>{median:,.0f}</strong><p>Median score · 300–900</p></div></section>', unsafe_allow_html=True)
cols = st.columns(3)
cols[0].metric("Borrowers", f"{len(rows):,}")
cols[1].metric("Transactions", f"{len(data):,}")
cols[2].metric("Scores below 550", f"{(table.credit_score < 550).sum():,}")
overview, detail = st.tabs(["Portfolio overview", "Borrower detail"])
with overview:
    left, right = st.columns([1, 2])
    with left:
        st.subheader("Score distribution")
        counts = table.risk_level.value_counts().reindex(BANDS, fill_value=0)
        for band, count in counts.items():
            st.progress(float(count / len(rows)), text=f"{band}  ·  {count:,}")
    with right:
        st.subheader("Borrower scores")
        search = st.text_input("Find a borrower", placeholder="Search by borrower ID")
        visible = table[table.user_id.str.contains(search, case=False, regex=False)]
        labels = {"user_id":"Borrower", "transactions":"Transactions", "risk_level":"Band", "credit_score":"Score"}
        st.dataframe(visible.rename(columns=labels), hide_index=True, width="stretch")
        st.download_button("Export scores", visible.to_csv(index=False), "flowfin-scores.csv", "text/csv")
with detail:
    borrower = st.selectbox("Select borrower", table.user_id)
    row = rows[table.index[table.user_id == borrower][0]]
    group = data[data.user_id == borrower]
    left, right = st.columns([1, 2])
    with left:
        st.metric("Borrower score", row["credit_score"])
        st.caption(f'{row["risk_level"]} · {len(group):,} transactions')
        st.subheader("Scorecard inputs")
        for name, comp in row["components"].items():
            st.progress(float(comp["score"] / 100), text=f"{name.replace('_',' ').title()} · {comp['score']:.0f}/100")
            st.caption(comp["explanation"])
    with right:
        st.subheader("Statement balance")
        balance = group.balance.reset_index(drop=True)
        balance.index += 1
        st.line_chart(balance.rename("Balance"), color="#197764", x_label="Transaction sequence")
        st.subheader("Transactions")
        st.dataframe(group.drop(columns=["txn_id","user_id"]), hide_index=True, width="stretch")
st.caption("Experimental transaction-based estimates. Predictive accuracy requires validation against independent borrower outcomes.")
