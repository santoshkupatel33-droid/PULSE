import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = Path(__file__).with_name("expenses.db")
CATEGORIES = ["Food", "Travel", "Shopping", "Education", "Bills", "Entertainment", "Health", "Other"]

st.set_page_config(page_title="PULSE | Money, in rhythm.", page_icon="✳️", layout="wide", initial_sidebar_state="expanded")

# ---------- Visual identity ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
  --bg: #0d0d12;
  --panel: #171720;
  --panel2: #1d1d29;
  --line: rgba(255,255,255,.085);
  --muted: #9292a6;
  --text: #f4f2fb;
  --lime: #c7f36b;
  --purple: #a78bfa;
  --pink: #f0a6d8;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background:
  radial-gradient(ellipse at 78% 0%, rgba(124,86,220,.17), transparent 34%),
  radial-gradient(ellipse at 0% 35%, rgba(199,243,107,.055), transparent 30%),
  var(--bg); color: var(--text); }
.block-container { max-width: 1420px; padding-top: 2.1rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #111119; border-right: 1px solid var(--line); }
[data-testid="stSidebar"] * { color: var(--text); }
h1,h2,h3 { font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -.04em; color: var(--text); }
h1 { font-size: 2.45rem !important; font-weight: 700 !important; }
h2 { font-size: 1.55rem !important; font-weight: 650 !important; }
h3 { font-size: 1.12rem !important; font-weight: 650 !important; }
p, label, span { color: inherit; }
small, .muted { color: var(--muted) !important; }
[data-testid="stMetric"] { background: linear-gradient(145deg, #20202c, #171720); border: 1px solid var(--line); padding: 19px 20px; border-radius: 19px; box-shadow: 0 12px 32px rgba(0,0,0,.16); }
[data-testid="stMetricLabel"] { color: #aaa9bc !important; font-size: .82rem !important; }
[data-testid="stMetricValue"] { color: #fff !important; font-family: 'Space Grotesk',sans-serif; font-weight: 700; }
[data-testid="stMetricDelta"] { color: var(--lime) !important; }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  background: var(--lime) !important; color: #171a10 !important; border: 0 !important;
  border-radius: 12px !important; font-weight: 800 !important; padding: .62rem 1.05rem !important;
  transition: transform .15s ease, filter .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover { transform: translateY(-2px); filter: brightness(1.05); }
.stTextInput input, .stNumberInput input, .stDateInput input, .stSelectbox [data-baseweb="select"] > div, .stTextArea textarea {
  background: #20202c !important; color: #f4f2fb !important; border: 1px solid var(--line) !important; border-radius: 11px !important;
}
[data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--line); }
[data-baseweb="tab"] { background: #191923; border: 1px solid var(--line); border-radius: 11px 11px 0 0; color: #aaa9bc; padding: 10px 17px; }
[data-baseweb="tab"][aria-selected="true"] { background: #29263a; color: var(--lime); border-bottom: 2px solid var(--lime); }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 14px; overflow: hidden; }
hr { border-color: var(--line) !important; }
.pulse-brand { font-family:'Space Grotesk'; font-size:1.2rem; font-weight:800; letter-spacing:.13em; color:#fff; }
.pulse-brand span { color:var(--lime); }
.eyebrow { color:var(--lime); font-size:.72rem; font-weight:800; letter-spacing:.17em; text-transform:uppercase; }
.hero { background: linear-gradient(115deg, rgba(167,139,250,.19), rgba(199,243,107,.09)), #191923;
  border:1px solid rgba(255,255,255,.1); border-radius:24px; padding:25px 28px; margin: 5px 0 22px; position:relative; overflow:hidden; }
.hero:after { content:"✳"; position:absolute; right:30px; top:-35px; font-size:170px; color:rgba(199,243,107,.12); transform:rotate(15deg); }
.hero-title { font-family:'Space Grotesk'; font-size:2rem; font-weight:700; letter-spacing:-.05em; color:#fff; margin:5px 0 4px; }
.hero-sub { color:#b7b4c8; font-size:.93rem; }
.section-kicker { color:#aaa9bc; text-transform:uppercase; font-size:.72rem; letter-spacing:.14em; font-weight:800; margin-bottom:8px; }
div[data-testid="stAlert"] { border-radius:14px; }
</style>
""", unsafe_allow_html=True)

def connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def initialize_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_type TEXT NOT NULL CHECK(entry_type IN ('Income', 'Expense')),
                amount REAL NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                description TEXT,
                entry_date TEXT NOT NULL
            )
        """)

def load_data():
    with connect() as conn:
        df = pd.read_sql_query("SELECT * FROM transactions ORDER BY entry_date DESC, id DESC", conn)
    if not df.empty:
        df["entry_date"] = pd.to_datetime(df["entry_date"]).dt.date
    return df

def money(value):
    return f"₹{value:,.2f}"

initialize_db()

with st.sidebar:
    st.markdown('<div class="pulse-brand">✳ PUL<span>SE</span></div>', unsafe_allow_html=True)
    st.caption("MONEY, IN RHYTHM.")
    st.markdown("---")
    page = st.radio("WORKSPACE", ["Overview", "Add transaction", "Transactions", "Insights"], label_visibility="visible")
    st.markdown("---")
    st.markdown("**YOUR SPACE**")
    st.caption("A little more clarity.\nA little more control.")
    st.markdown("---")
    st.caption("PULSE · MINI PROJECT")

df = load_data()
income = float(df.loc[df.entry_type == "Income", "amount"].sum()) if not df.empty else 0.0
expenses = float(df.loc[df.entry_type == "Expense", "amount"].sum()) if not df.empty else 0.0
balance = income - expenses

st.markdown('<div class="eyebrow">PERSONAL FINANCE / YOUR DASHBOARD</div>', unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="eyebrow">✳ TAKE CONTROL OF YOUR CASH FLOW</div><div class="hero-title">Money moves. Stay in the loop.</div><div class="hero-sub">Track your spending, spot your habits, and make every rupee count.</div></div>', unsafe_allow_html=True)

if page == "Overview":
    st.markdown("### Your money at a glance")
    a,b,c = st.columns(3)
    a.metric("↗ TOTAL INCOME", money(income))
    b.metric("↘ TOTAL SPENT", money(expenses))
    c.metric("✳ AVAILABLE BALANCE", money(balance))
    st.write("")
    left, right = st.columns([1.15, .85], gap="large")
    with left:
        st.markdown("#### Spending breakdown")
        expense_df = df[df.entry_type == "Expense"] if not df.empty else pd.DataFrame()
        if not expense_df.empty:
            cat = expense_df.groupby("category", as_index=False)["amount"].sum()
            fig = px.pie(cat, names="category", values="amount", hole=.68,
                         color_discrete_sequence=["#c7f36b","#a78bfa","#f0a6d8","#69c7dc","#ffb86b","#8ed6a8","#e58d8d","#aaa9bc"])
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eeeaf8",
                              legend_title_text="", margin=dict(t=8,b=8,l=8,r=8), height=320)
            fig.update_traces(textposition="inside", textinfo="percent")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Your spending chart will appear here after you add an expense.")
    with right:
        st.markdown("#### Recent activity")
        if not df.empty:
            recent = df.head(6)
            for row in recent.itertuples():
                sign = "+" if row.entry_type == "Income" else "−"
                color = "#c7f36b" if row.entry_type == "Income" else "#f0a6d8"
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 13px;margin:8px 0;background:#191923;border:1px solid rgba(255,255,255,.07);border-radius:13px">
                  <div><div style="font-weight:700;color:#f4f2fb">{row.category}</div><div style="font-size:.75rem;color:#9292a6">{row.description or row.entry_type} · {row.entry_date}</div></div>
                  <div style="font-family:'Space Grotesk';font-weight:700;color:{color}">{sign}{money(row.amount)}</div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No activity yet. Add your first transaction to get started.")
    st.markdown("#### Monthly flow")
    if not df.empty:
        monthly = df.copy()
        monthly["month"] = pd.to_datetime(monthly["entry_date"]).dt.to_period("M").astype(str)
        monthly = monthly.groupby(["month","entry_type"], as_index=False)["amount"].sum()
        fig = px.bar(monthly, x="month", y="amount", color="entry_type", barmode="group",
                     color_discrete_map={"Income":"#c7f36b","Expense":"#a78bfa"})
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#eeeaf8",
                          margin=dict(t=15,b=15,l=10,r=10), legend_title_text="", height=300,
                          xaxis_title="", yaxis_title="Amount (₹)")
        fig.update_xaxes(gridcolor="rgba(255,255,255,.07)")
        fig.update_yaxes(gridcolor="rgba(255,255,255,.07)")
        st.plotly_chart(fig, use_container_width=True)

elif page == "Add transaction":
    st.markdown("### Add to your money story")
    st.caption("Log it now. Understand it later.")
    with st.form("add_transaction", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            entry_type = st.selectbox("Transaction type", ["Expense", "Income"])
            amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0, format="%.2f")
            category = st.selectbox("Category", CATEGORIES)
        with col2:
            entry_date = st.date_input("Date", value=date.today())
            description = st.text_input("What's it for?", placeholder="e.g. Coffee, bus pass, pocket money")
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        submitted = st.form_submit_button("✳ Save transaction", use_container_width=True)
        if submitted:
            with connect() as conn:
                conn.execute("INSERT INTO transactions (entry_type,amount,category,description,entry_date) VALUES (?,?,?,?,?)",
                             (entry_type, amount, category, description.strip(), entry_date.isoformat()))
            st.success("Saved. Your dashboard is up to date!")
            st.rerun()

elif page == "Transactions":
    st.markdown("### Your transaction history")
    if df.empty:
        st.info("Nothing here yet. Add a transaction to build your history.")
    else:
        f1,f2 = st.columns(2)
        with f1:
            type_filter = st.selectbox("Filter by type", ["All", "Income", "Expense"])
        with f2:
            category_filter = st.selectbox("Filter by category", ["All"] + CATEGORIES)
        view = df.copy()
        if type_filter != "All":
            view = view[view.entry_type == type_filter]
        if category_filter != "All":
            view = view[view.category == category_filter]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.markdown("#### Edit or remove an entry")
        labels = {f"#{r.id} · {r.entry_type} · {money(r.amount)} · {r.category} · {r.entry_date}": int(r.id) for r in df.itertuples()}
        selected_label = st.selectbox("Choose transaction", list(labels.keys()))
        selected_id = labels[selected_label]
        row = df[df.id == selected_id].iloc[0]
        with st.form("edit_transaction"):
            x1,x2 = st.columns(2)
            with x1:
                new_type = st.selectbox("Type", ["Expense","Income"], index=["Expense","Income"].index(row.entry_type))
                new_amount = st.number_input("Amount (₹)", min_value=1.0, value=float(row.amount), step=10.0)
                new_category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(row.category) if row.category in CATEGORIES else 0)
            with x2:
                new_date = st.date_input("Date", value=row.entry_date)
                new_description = st.text_input("Description", value=str(row.description or ""))
            update = st.form_submit_button("Update transaction")
            if update:
                with connect() as conn:
                    conn.execute("UPDATE transactions SET entry_type=?,amount=?,category=?,description=?,entry_date=? WHERE id=?",
                                 (new_type,new_amount,new_category,new_description.strip(),new_date.isoformat(),selected_id))
                st.success("Transaction updated.")
                st.rerun()
        if st.button("Delete selected transaction"):
            with connect() as conn:
                conn.execute("DELETE FROM transactions WHERE id=?", (selected_id,))
            st.success("Transaction deleted.")
            st.rerun()

elif page == "Insights":
    st.markdown("### The numbers behind your habits")
    st.caption("Pick a date range to explore your cash flow.")
    if df.empty:
        st.info("Insights will appear after you add some transactions.")
    else:
        d1,d2 = st.columns(2)
        start = d1.date_input("From", value=min(df.entry_date))
        end = d2.date_input("To", value=max(df.entry_date))
        view = df[(df.entry_date >= start) & (df.entry_date <= end)]
        inc = float(view.loc[view.entry_type == "Income","amount"].sum())
        exp = float(view.loc[view.entry_type == "Expense","amount"].sum())
        a,b,c = st.columns(3)
        a.metric("Income in period",money(inc))
        b.metric("Spent in period",money(exp))
        c.metric("Net flow",money(inc-exp))
        st.dataframe(view,use_container_width=True,hide_index=True)
        st.download_button("↓ Export this report as CSV", data=view.to_csv(index=False).encode("utf-8"),
                           file_name="pulse_expense_report.csv", mime="text/csv")
        only_exp = view[view.entry_type == "Expense"]
        if not only_exp.empty:
            cat = only_exp.groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
            fig = px.bar(cat,x="category",y="amount",color="amount",
                         color_continuous_scale=["#a78bfa","#c7f36b"])
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#eeeaf8",
                              coloraxis_showscale=False,margin=dict(t=15,b=10,l=10,r=10),height=300,
                              xaxis_title="",yaxis_title="Amount (₹)")
            st.plotly_chart(fig,use_container_width=True)

st.markdown("<div style='text-align:center;color:#77778b;font-size:.75rem;padding:35px 0 5px'>✳ PULSE · PERSONAL FINANCE, WITH A LITTLE MORE FEELING.</div>", unsafe_allow_html=True)
