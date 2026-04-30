import json
import logging
from typing import Any

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from .llm import get_llm
from .state.interaction_state import InteractionState
from .tools_impl import TOOL_REGISTRY

logger = logging.getLogger(__name__)


class ToolDecision(BaseModel):
    tool_name: str = Field(
        description="One of: log_interaction_tool, edit_interaction_tool, get_hcp_history_tool, summarize_interaction_tool, suggest_follow_up_tool"
    )
    tool_args: dict[str, Any] = Field(default_factory=dict)


class IntentDecision(BaseModel):
    intent: str = Field(description="One of: log, edit, history, summarize, follow_up")


def _keyword_intent(state: InteractionState) -> str | None:
    user_input = (state.get("user_input") or "").lower()
    if state.get("mode") == "form":
        return "log"
    if any(k in user_input for k in ["edit interaction", "update interaction", "change note"]):
        return "edit"
    if any(k in user_input for k in ["history", "what happened"]):
        return "history"
    if any(k in user_input for k in ["summarize", "summary", "last interaction", "last visit", "outcome"]):
        return "summarize"
    if any(k in user_input for k in ["follow up", "next action"]):
        return "follow_up"
    return None


def classify_intent_node(state: InteractionState) -> InteractionState:
    forced_tool = state.get("context", {}).get("forced_tool", "")
    forced_map = {
        "log_interaction_tool": "log",
        "edit_interaction_tool": "edit",
        "get_hcp_history_tool": "history",
        "summarize_interaction_tool": "summarize",
        "suggest_follow_up_tool": "follow_up",
    }
    if forced_tool in forced_map:
        intent = forced_map[forced_tool]
        logger.info("intent_classification forced intent=%s", intent)
        return {**state, "intent": intent}
    keyword_intent = _keyword_intent(state)
    if keyword_intent:
        logger.info("intent_classification keyword intent=%s", keyword_intent)
        return {**state, "intent": keyword_intent}
    llm = get_llm()
    classifier = llm.with_structured_output(IntentDecision)
    decision = classifier.invoke(
        "You are a CRM intent classifier. Select exactly one intent.\n"
        "Intents: log, edit, history, summarize, follow_up.\n"
        f"MODE: {state.get('mode', 'chat')}\n"
        f"INPUT: {state.get('user_input', '')}\n"
        f"CONTEXT: {json.dumps(state.get('context', {}))}"
    )
    logger.info("intent_classification llm intent=%s", decision.intent)
    return {**state, "intent": decision.intent}


def route_node(state: InteractionState) -> InteractionState:
    context = state.get("context", {}) or {}
    intent = state.get("intent", "")
    intent_to_tool = {
        "log": "log_interaction_tool",
        "edit": "edit_interaction_tool",
        "history": "get_hcp_history_tool",
        "summarize": "summarize_interaction_tool",
        "follow_up": "suggest_follow_up_tool",
    }
    tool_name = intent_to_tool.get(intent)
    if tool_name not in TOOL_REGISTRY:
        logger.error("routing_failed intent=%s", intent)
        return {**state, "selected_tool": "", "tool_args": context}
    logger.info("routing_success intent=%s selected_tool=%s", intent, tool_name)
    return {
        **state,
        "selected_tool": tool_name,
        "tool_args": context,
    }


def tool_node(state: InteractionState) -> InteractionState:
    tool_name = state.get("selected_tool", "")
    tool_fn = TOOL_REGISTRY.get(tool_name)
    if tool_fn is None:
        result = {"status": "error", "message": "No tool selected. Tool execution is mandatory."}
    else:
        base_payload = {
            "mode": state.get("mode"),
            "user_input": state.get("user_input"),
            "context": state.get("context", {}),
        }
        payload = {**base_payload, **state.get("tool_args", {})}
        logger.info("tool_execute=%s", tool_name)
        result = tool_fn(payload)
    if tool_name in {"get_hcp_history_tool", "summarize_interaction_tool", "suggest_follow_up_tool"}:
        history_data = result.get("items", [])
    else:
        history_data = []
    next_state = {**state, "tool_result": result, "history_data": history_data}
    return next_state


def respond_node(state: InteractionState) -> InteractionState:
    history_data = state.get("history_data", [])
    tool_result = state.get("tool_result", {})
    selected_tool = state.get("selected_tool", "")
    intent = state.get("intent", "")

    if tool_result.get("status") == "error":
        return {**state, "response": str(tool_result.get("message", "Tool execution failed."))}
    if selected_tool == "log_interaction_tool":
        interaction_id = tool_result.get("interaction", {}).get("id", "unknown")
        return {**state, "response": f"Interaction logged successfully. ID: {interaction_id}."}
    if selected_tool == "edit_interaction_tool":
        interaction_id = tool_result.get("interaction", {}).get("id", "unknown")
        return {**state, "response": f"Interaction {interaction_id} updated successfully."}

    rows_returned = int(tool_result.get("rows_returned", 0))
    if (not isinstance(history_data, list) or len(history_data) == 0) and rows_returned > 0:
        raise Exception("STATE LOSS DETECTED")
    if not isinstance(history_data, list) or len(history_data) == 0:
        return {**state, "response": "No interaction history available."}

    if intent == "history":
        lines = [
            f"- {row.get('date')}: products [{row.get('products_discussed')}], outcome [{row.get('outcome')}]"
            for row in history_data[:8]
        ]
        return {**state, "response": "Interaction timeline:\n" + "\n".join(lines)}

    llm = get_llm()
    if intent == "summarize":
        prompt = (
            "Create one concise paragraph summary from this interaction history.\n"
            f"HISTORY: {json.dumps(history_data)}"
        )
        message = llm.invoke(prompt)
        return {**state, "response": message.content}

    if intent == "follow_up":
        prompt = (
            "Create one recommendation block (3 bullets max) based on this interaction history.\n"
            f"HISTORY: {json.dumps(history_data)}"
        )
        message = llm.invoke(prompt)
        return {**state, "response": message.content}

    return {**state, "response": "Request processed successfully."}


def build_graph():
    graph = StateGraph(InteractionState)
    graph.add_node("intent_classifier", classify_intent_node)
    graph.add_node("router", route_node)
    graph.add_node("tool_executor", tool_node)
    graph.add_node("respond", respond_node)
    graph.add_edge(START, "intent_classifier")
    graph.add_edge("intent_classifier", "router")
    graph.add_edge("router", "tool_executor")
    graph.add_edge("tool_executor", "respond")
    graph.add_edge("respond", END)
    return graph.compile()


def run_agent(user_input: str, mode: str = "chat", context: dict | None = None) -> dict[str, Any]:
    app = build_graph()
    initial_state: InteractionState = {
        "mode": "form" if mode == "form" else "chat",
        "user_input": user_input,
        "context": context or {},
    }
    final_state = app.invoke(initial_state)
    return {
        "tool_used": final_state.get("selected_tool"),
        "tool_result": final_state.get("tool_result"),
        "response": final_state.get("response"),
    }
