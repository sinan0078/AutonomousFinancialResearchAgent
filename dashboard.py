import streamlit as st

from agent.core import AutonomousResearchAgent
from config.settings import get_settings

st.set_page_config(page_title="Research desk", page_icon="📑", layout="wide")
settings = get_settings()
with st.sidebar:
    st.header("Data connections")
    for name, key in [("FMP", settings.fmp_api_key), ("Alpha Vantage", settings.alpha_vantage_api_key),
                      ("OpenAI", settings.openai_api_key)]:
        st.write(name, "· configured" if key else "· no key")
    st.caption("Key presence only. Provider access is checked during research.")
    st.divider()
    st.write("**Coverage**")
    st.caption("Local SEC documents and optional company profiles, annual results and transcripts. No live news.")
    st.caption("Queries and reports are saved locally. With OpenAI configured, questions and evidence are sent for synthesis.")

st.caption("FINANCIAL RESEARCH  /  WORKSPACE")
st.title("Research desk")
st.write("Use company names or $tickers. Include the quarter and year for transcripts.")
with st.form("research"):
    query = st.text_input("Research question", "Review BITW 10-Q risk factors", max_chars=500)
    submit = st.form_submit_button("Run research", type="primary")
if submit:
    st.session_state.pop("result", None)
    try:
        with st.spinner("Checking filings and financial records…"):
            st.session_state.result = AutonomousResearchAgent().run(query)
    except ValueError as exc:
        st.error(str(exc))
    except Exception:
        st.error("Research failed. Check file permissions and provider configuration.")
if "result" in st.session_state:
    result = st.session_state.result
    st.divider()
    st.text(result["query"])
    a, b, c = st.columns(3)
    a.metric("Sources", len(result["sources"]))
    b.metric("Limitations", len(result["limitations"]))
    c.metric("Summary", result["mode"].upper())
    overview, report, trace = st.tabs(["Findings", "Full report", "Tool activity"])
    with overview:
        st.text(result["summary"])
        for gap in result["limitations"]:
            st.text("• " + gap)
        st.subheader("Source index")
        for index, source in enumerate(result["sources"], 1):
            st.text(f"[{index}] {source}")
    with report:
        st.download_button("Download Markdown", result["report"], "research.md", "text/markdown")
        st.text(result["report"])
    with trace:
        st.table([{"Tool": o["tool"], "Symbol": o.get("ticker") or "—",
                   "Status": "OK" if o["ok"] else "Unavailable", "Provider": o.get("provider", "—")}
                  for o in result["observations"]])
else:
    st.info("Try ‘Compare Microsoft and Apple’ or ‘$NVDA earnings Q1 2025’. BITW works with the bundled filing offline.")
