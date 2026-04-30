import json
import re
import logging
from datetime import date
from typing import Any

from pydantic import BaseModel, Field

from db.repository import create_interaction, get_hcp_interactions, normalize_hcp_name, update_interaction
from agent.langgraph.llm import get_llm

logger = logging.getLogger(__name__)


class ExtractedInteraction(BaseModel):
    hcp_name: str
    date: str
    products_discussed: str
    notes: str = ""
    summary: str
    outcome: str = ""


def _extract_hcp_name(payload: dict[str, Any]) -> str:
    direct_name = payload.get("hcp_name") or payload.get("hcpId") or payload.get("hcp_id")
    if direct_name:
        return str(direct_name).strip()
    text = str(payload.get("user_input") or "")
    patterns = [
        r"(?:with|of|for)\s+(Dr\.?\s+[A-Za-z][A-Za-z\-\s]+)",
        r"(Dr\.?\s+[A-Za-z][A-Za-z\-\s]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return ""


def log_interaction_tool(payload: dict[str, Any]) -> dict[str, Any]:
    llm = get_llm()
    extractor = llm.with_structured_output(ExtractedInteraction)
    extracted = extractor.invoke(
        "Extract hcp_name, date (YYYY-MM-DD), products_discussed, notes, summary, outcome from this input. "
        "If missing, infer conservative defaults.\n"
        f"INPUT: {json.dumps(payload)}"
    )
    parsed_date = date.fromisoformat(extracted.date)
    saved = create_interaction(
        hcp_name=extracted.hcp_name,
        date_value=parsed_date,
        products_discussed=extracted.products_discussed,
        notes=extracted.notes,
        summary=extracted.summary,
        outcome=extracted.outcome,
    )
    return {"status": "logged", "interaction": saved}


def edit_interaction_tool(payload: dict[str, Any]) -> dict[str, Any]:
    interaction_id = payload.get("interaction_id", "")
    updates = {
        "hcp_name": payload.get("hcp_name"),
        "date": payload.get("date"),
        "products_discussed": payload.get("products_discussed"),
        "summary": payload.get("summary"),
        "notes": payload.get("notes"),
        "outcome": payload.get("outcome"),
    }
    updated = update_interaction(interaction_id=interaction_id, updates=updates)
    if updated is None:
        return {"status": "not_found", "message": "Interaction not found"}
    return {"status": "updated", "interaction": updated}


def get_hcp_history_tool(payload: dict[str, Any]) -> dict[str, Any]:
    queried_hcp_name = _extract_hcp_name(payload)
    normalized_hcp_name = normalize_hcp_name(queried_hcp_name)
    history = get_hcp_interactions(queried_hcp_name)
    logger.info("history_rows_returned=%s", len(history))
    return {"status": "ok", "hcp_name": normalized_hcp_name, "items": history, "rows_returned": len(history)}


def summarize_interaction_tool(payload: dict[str, Any]) -> dict[str, Any]:
    queried_hcp_name = _extract_hcp_name(payload)
    normalized_hcp_name = normalize_hcp_name(queried_hcp_name)
    history = get_hcp_interactions(queried_hcp_name)
    logger.info("summarize_rows_returned=%s", len(history))
    if not history:
        return {"status": "no_data", "message": f"No interaction history found for {normalized_hcp_name}.", "items": [], "rows_returned": 0}
    return {"status": "ok", "hcp_name": normalized_hcp_name, "items": history, "rows_returned": len(history)}


def suggest_follow_up_tool(payload: dict[str, Any]) -> dict[str, Any]:
    queried_hcp_name = _extract_hcp_name(payload)
    normalized_hcp_name = normalize_hcp_name(queried_hcp_name)
    history = get_hcp_interactions(queried_hcp_name)
    logger.info("follow_up_rows_returned=%s", len(history))
    if not history:
        return {"status": "no_data", "message": f"No interaction history found for {normalized_hcp_name}.", "items": [], "rows_returned": 0}
    return {"status": "ok", "hcp_name": normalized_hcp_name, "items": history, "rows_returned": len(history)}


TOOL_REGISTRY = {
    "log_interaction_tool": log_interaction_tool,
    "edit_interaction_tool": edit_interaction_tool,
    "get_hcp_history_tool": get_hcp_history_tool,
    "summarize_interaction_tool": summarize_interaction_tool,
    "suggest_follow_up_tool": suggest_follow_up_tool,
}
