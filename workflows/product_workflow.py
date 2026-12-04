from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from agents.requirement_agent import requirement_agent
from agents.user_story_agent import user_story_agent
from agents.backlog_agent import backlog_agent
from agents.prd_agent import prd_agent
from agents.prototype_agent import prototype_agent
from agents.review_agent import review_agent

class ProductState(TypedDict, total=False):
    requirement: str
    analysis: str
    stories: str
    feedback: str
    backlog: str
    prd: str
    prd_feedback: str
    prd_template: str
    prototype: str
    prototype_parts: str
    prototype_review: str
    prototype_feedback: str
    product_name: str
    product_type: str
    domain_notes: str
    theme: str
    author: str
    version: str
    platform: str

# Phase 1: Agent 1 -> Agent 2
_g1 = StateGraph(ProductState)
_g1.add_node("requirements", requirement_agent)
_g1.add_node("stories", user_story_agent)
_g1.add_edge(START, "requirements")
_g1.add_edge("requirements", "stories")
_g1.add_edge("stories", END)
analysis_graph = _g1.compile()

# Phase 2 (after approval): Agent 3 -> Agent 4
_g2 = StateGraph(ProductState)
_g2.add_node("backlog", backlog_agent)
_g2.add_node("prd", prd_agent)
_g2.add_edge(START, "backlog")
_g2.add_edge("backlog", "prd")
_g2.add_edge("prd", END)
delivery_graph = _g2.compile()

# Phase 3: Agent 5 -> Agent 6
_g3 = StateGraph(ProductState)
_g3.add_node("build_prototype", prototype_agent)
_g3.add_node("review_prototype", review_agent)
_g3.add_edge(START, "build_prototype")
_g3.add_edge("build_prototype", "review_prototype")
_g3.add_edge("review_prototype", END)
prototype_graph = _g3.compile()