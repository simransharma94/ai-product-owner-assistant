from pathlib import Path
from export import md_to_docx, md_to_pdf
import streamlit as st
from workflows.product_workflow import analysis_graph, delivery_graph
from agents.user_story_agent import user_story_agent
from agents.prd_agent import prd_agent
import streamlit.components.v1 as components
from workflows.product_workflow import analysis_graph, delivery_graph, prototype_graph
from agents.prototype_agent import prototype_agent
from agents.review_agent import review_agent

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

if ss.stage == "input":
    req = st.text_area("Business requirement", height=300)
    if st.button("Generate analysis & user stories", type="primary") and req.strip():
        state = {"requirement": req}
        with st.status("Agents are working...", expanded=True) as status:
            for update in analysis_graph.stream(state, stream_mode="updates"):
                for node, result in update.items():
                    st.write(f"Finished: {node}")
                    state.update(result)
            status.update(label="Done", state="complete")
        ss.state = state
        ss.stage = "review"
        st.rerun()

elif ss.stage == "review":
    st.subheader("Requirement analysis")
    st.markdown(ss.state["analysis"])
    st.subheader("User stories & acceptance criteria")
    st.markdown(ss.state["stories"])
    st.divider()
    feedback = st.text_area("Product Owner feedback (for changes)")
    c1, c2 = st.columns(2)
    if c1.button("Approve and continue", type="primary"):
        with st.spinner("Building backlog and PRD..."):
            ss.state = delivery_graph.invoke(ss.state)
        ss.stage = "done"
        st.rerun()
    if c2.button("Request changes") and feedback.strip():
        with st.spinner("Revising stories..."):
            ss.state["feedback"] = feedback
            ss.state.update(user_story_agent(ss.state))
        st.rerun()

elif ss.stage == "done":
    st.subheader("MVP backlog")
    st.markdown(ss.state["backlog"])
    st.subheader("Product Requirements Document")
    st.markdown(ss.state["prd"])
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/PRD.md").write_text(ss.state["prd"], encoding="utf-8")

    st.divider()
    st.subheader("Download PRD")
    d1, d2, d3 = st.columns(3)
    d1.download_button(
        "Download Word (.docx)", md_to_docx(ss.state["prd"]), file_name="PRD.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
    d2.download_button(
        "Download PDF", md_to_pdf(ss.state["prd"]), file_name="PRD.pdf", mime="application/pdf",
    )
    d3.download_button("Download Markdown (.md)", ss.state["prd"], file_name="PRD.md")

    st.divider()
    st.subheader("Review the PRD")
    prd_fb = st.text_area("What should change in the PRD?", key="prd_fb")
    c1, c2, c3 = st.columns(3)
    if c1.button("Update PRD", type="primary") and prd_fb.strip():
        with st.spinner("Updating PRD..."):
            ss.state["prd_feedback"] = prd_fb
            ss.state.update(prd_agent(ss.state))
        st.rerun()
    if c2.button("Back to user stories"):
        ss.state.pop("prd", None)
        ss.state.pop("prd_feedback", None)
        ss.stage = "review"
        st.rerun()
    if c3.button("Start over"):
        ss.stage, ss.state = "input", {}
        st.rerun()

    st.divider()
    if st.button("Create working prototype →", type="primary"):
        build_prototype()
elif ss.stage == "prototype":
    st.subheader("Working prototype")
    components.html(ss.state["prototype"], height=900, scrolling=True)
    Path("outputs").mkdir(exist_ok=True)
    Path("outputs/prototype.html").write_text(ss.state["prototype"], encoding="utf-8")
    st.download_button("Download prototype (.html)", ss.state["prototype"],
                       file_name="yoga_prototype.html", mime="text/html")

    st.divider()
    st.subheader("Prototype review")
    st.markdown(ss.state["prototype_review"])

    st.divider()
    fb = st.text_area("What should change? (leave empty to fix the review findings)", key="proto_fb")
    c1, c2, c3 = st.columns(3)
    if c1.button("Improve prototype", type="primary"):
        with st.spinner("Improving and re-reviewing..."):
            ss.state["prototype_feedback"] = fb.strip() or "Fix all issues listed in the review findings."
            ss.state.update(prototype_agent(ss.state))
            ss.state.update(review_agent(ss.state))
        st.rerun()
    if c2.button("Back to PRD"):
        ss.stage = "done"
        st.rerun()
    if c3.button("Start over"):
        ss.stage, ss.state = "input", {}
        st.rerun()