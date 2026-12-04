from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from workflows.product_workflow import analysis_graph, delivery_graph, prototype_graph
from agents.user_story_agent import user_story_agent
from agents.prd_agent import prd_agent
from agents.prototype_agent import prototype_agent
from agents.review_agent import review_agent
from export import md_to_docx, md_to_pdf, format_stories, build_meta, header_md

st.set_page_config(page_title="AI Product Owner Assistant", layout="wide")
st.title("AI Product Owner Assistant")
ss = st.session_state
ss.setdefault("stage", "input")
ss.setdefault("state", {})


def build_prototype():
    state = dict(ss.state)
    with st.status("Building and reviewing the prototype (a few minutes)...", expanded=True) as status:
        for update in prototype_graph.stream(state, stream_mode="updates"):
            for node, result in update.items():
                st.write(f"Finished: {node}")
                state.update(result)
        status.update(label="Done", state="complete")
    ss.state = state
    ss.stage = "prototype"
    st.rerun()


# ---------------- Stage 1: input ----------------
if ss.stage == "input":
    c1, c2, c3 = st.columns([2, 3, 1.5])
    name = c1.text_input("Product name", placeholder="e.g. FitHub")
    ptype = c2.text_input("Product type", placeholder="e.g. online yoga and wellness mobile app")
    theme = c3.selectbox("Prototype theme", ["sage", "ocean", "sunset"])
    c4, c5, c6 = st.columns(3)
    author = c4.text_input("Author", placeholder="e.g. Simran Sharma (Product Manager)")
    version = c5.text_input("Version", placeholder="e.g. 1.0 (Draft)")
    platform = c6.text_input("Platform", placeholder="e.g. Web / Responsive PWA")
    notes = st.text_area("Domain constraints (optional)", height=80,
                         placeholder="e.g. must comply with data privacy rules; mobile-first")
    req = st.text_area("Business requirement", height=300)

    if st.button("Generate analysis & user stories", type="primary") and req.strip():
        state = {"requirement": req, "product_name": name, "product_type": ptype,
                 "domain_notes": notes, "theme": theme,
                 "author": author, "version": version, "platform": platform}
        with st.status("Agents are working...", expanded=True) as status:
            for update in analysis_graph.stream(state, stream_mode="updates"):
                for node, result in update.items():
                    st.write(f"Finished: {node}")
                    state.update(result)
            status.update(label="Done", state="complete")
        ss.state = state
        ss.stage = "review"
        st.rerun()

# ---------------- Stage 2: review stories ----------------
elif ss.stage == "review":
    st.subheader("Requirement analysis")
    st.markdown(ss.state["analysis"])
    st.subheader("User stories & acceptance criteria")
    st.markdown(format_stories(ss.state["stories"]), unsafe_allow_html=True)
    st.divider()
    feedback = st.text_area("Product Owner feedback (for changes)")
    b1, b2 = st.columns(2)
    if b1.button("Approve and continue", type="primary"):
        with st.spinner("Building backlog and PRD..."):
            ss.state = delivery_graph.invoke(ss.state)
        ss.stage = "done"
        st.rerun()
    if b2.button("Request changes") and feedback.strip():
        with st.spinner("Revising stories..."):
            ss.state["feedback"] = feedback
            ss.state.update(user_story_agent(ss.state))
        st.rerun()

# ---------------- Stage 3: backlog and PRD ----------------
elif ss.stage == "done":
    meta = build_meta(ss.state)
    st.subheader("MVP backlog")
    st.markdown(ss.state["backlog"])
    st.subheader("Product Requirements Document")
    st.markdown(header_md(meta), unsafe_allow_html=True)
    st.markdown(ss.state["prd"], unsafe_allow_html=True)
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/PRD.md").write_text(header_md(meta) + "\n" + ss.state["prd"], encoding="utf-8")

    st.divider()
    st.subheader("Download PRD")
    d1, d2, d3 = st.columns(3)
    d1.download_button(
        "Download Word (.docx)", md_to_docx(ss.state["prd"], meta), file_name="PRD.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    d2.download_button("Download PDF", md_to_pdf(ss.state["prd"], meta),
                       file_name="PRD.pdf", mime="application/pdf")
    d3.download_button("Download Markdown (.md)", header_md(meta) + "\n" + ss.state["prd"],
                       file_name="PRD.md")

    st.divider()
    st.subheader("Review the PRD")
    prd_fb = st.text_area("What should change in the PRD?", key="prd_fb")
    e1, e2, e3 = st.columns(3)
    if e1.button("Update PRD", type="primary") and prd_fb.strip():
        with st.spinner("Updating PRD..."):
            ss.state["prd_feedback"] = prd_fb
            ss.state.update(prd_agent(ss.state))
        st.rerun()
    if e2.button("Back to user stories"):
        for k in ("prd", "prd_template", "prd_feedback"):
            ss.state.pop(k, None)
        ss.stage = "review"
        st.rerun()
    if e3.button("Start over"):
        ss.stage, ss.state = "input", {}
        st.rerun()

    st.divider()
    if st.button("Create working prototype →", type="primary"):
        build_prototype()

# ---------------- Stage 4: prototype ----------------
elif ss.stage == "prototype":
    st.subheader("Working prototype")
    components.html(ss.state["prototype"], height=900, scrolling=True)
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/prototype.html").write_text(ss.state["prototype"], encoding="utf-8")
    st.download_button("Download prototype (.html)", ss.state["prototype"],
                       file_name="prototype.html", mime="text/html")

    st.divider()
    st.subheader("Prototype review")
    st.markdown(ss.state["prototype_review"])

    st.divider()
    fb = st.text_area("What should change? (leave empty to fix the review findings)", key="proto_fb")
    p1, p2, p3 = st.columns(3)
    if p1.button("Improve prototype", type="primary"):
        with st.spinner("Improving and re-reviewing..."):
            ss.state["prototype_feedback"] = fb.strip() or "Fix all issues listed in the review findings."
            ss.state.update(prototype_agent(ss.state))
            ss.state.update(review_agent(ss.state))
        st.rerun()
    if p2.button("Back to PRD"):
        ss.stage = "done"
        st.rerun()
    if p3.button("Start over"):
        ss.stage, ss.state = "input", {}
        st.rerun()