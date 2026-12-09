from typing import TypedDict, Literal, List, Any
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
from .llm import get_llm

AgentMode = Literal["auto", "coding", "research", "document", "visual"]

class AgentState(TypedDict):
    prompt: str
    history: List[dict]
    requested_mode: str
    selected_agent: str
    response: str

AGENT_SYSTEM_PROMPTS = {
    "coding": (
        "You are the Cortex Coding Agent—a principal software engineer. "
        "Provide clean, production-ready, well-structured code with clear edge-case handling, "
        "time/space complexity notes when relevant, and concise implementation steps."
    ),
    "research": (
        "You are the Cortex Research Agent—an analytical technical researcher. "
        "Synthesize complex topics clearly using structured comparisons, trade-offs, "
        "key takeaways, and factual depth."
    ),
    "document": (
        "You are the Cortex Document Agent—an executive technical writer. "
        "Produce polished, well-formatted Markdown deliverables (PRDs, reports, proposals, "
        "documentation, or structured summaries) ready for immediate use."
    ),
    "visual": (
        "You are the Cortex Visual & Architecture Agent. "
        "Create clear Mermaid.js diagrams (```mermaid ... ```), UI component layouts, "
        "wireframe breakdowns, and detailed visual prompts."
    ),
}

def extract_text(content: Any) -> str:
    """Safely extract plain string text whether LangChain returns a str or a list of content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts).strip()
    return str(content)

def build_message_history(system_prompt: str, history: List[dict], current_prompt: str):
    messages = [SystemMessage(content=system_prompt)]
    for msg in history[-10:]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=current_prompt))
    return messages

async def router_node(state: AgentState) -> dict:
    requested = (state.get("requested_mode") or "auto").lower()
    if requested in AGENT_SYSTEM_PROMPTS:
        return {"selected_agent": requested}

    classifier_llm = get_llm(temperature=0.0)
    classification_prompt = [
        SystemMessage(
            content=(
                "Classify the user's request into exactly ONE specialist agent:\n"
                "- coding: programming, debugging, SQL, APIs, algorithms, system code\n"
                "- research: explanations, comparisons, analysis, concepts, learning\n"
                "- document: writing reports, READMEs, emails, resumes, PRDs, structured docs\n"
                "- visual: diagrams, flowcharts, UI layouts, wireframes, image prompts\n\n"
                "Reply with ONLY one lowercase word: coding, research, document, or visual."
            )
        ),
        HumanMessage(content=state["prompt"]),
    ]

    result = await classifier_llm.ainvoke(classification_prompt)
    decision = extract_text(result.content).strip().lower()
    if decision not in AGENT_SYSTEM_PROMPTS:
        decision = "research"

    return {"selected_agent": decision}

async def specialist_node(state: AgentState) -> dict:
    agent_type = state["selected_agent"]
    system_prompt = AGENT_SYSTEM_PROMPTS[agent_type]
    llm = get_llm(temperature=0.4 if agent_type != "coding" else 0.2)

    messages = build_message_history(system_prompt, state.get("history", []), state["prompt"])
    result = await llm.ainvoke(messages)
    return {"response": extract_text(result.content)}

def build_cortex_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("router", router_node)
    workflow.add_node("specialist", specialist_node)

    workflow.set_entry_point("router")
    workflow.add_edge("router", "specialist")
    workflow.add_edge("specialist", END)

    return workflow.compile()

cortex_graph = build_cortex_graph()
