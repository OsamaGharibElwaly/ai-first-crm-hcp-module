from typing import Any

from app.schemas.interaction import (
    ChatInteractionRequest,
    EditInteractionRequest,
    LogInteractionRequest,
)

try:
    from agent.langgraph.main import run_agent
except Exception:  # pragma: no cover
    run_agent = None


class LangGraphAgentClient:
    def process_log_interaction(self, payload: LogInteractionRequest) -> dict[str, Any]:
        if run_agent is None:
            raise RuntimeError("LangGraph agent is unavailable. Check backend dependencies and PYTHONPATH.")
        return run_agent(
            user_input=(
                f"Log this interaction for HCP {payload.hcp_name} ({payload.hcp_id}). "
                f"Products: {', '.join(payload.products)}. Notes: {payload.notes}. Outcome: {payload.outcome}."
            ),
            mode="form",
            context={
                **payload.model_dump(),
                "forced_tool": "log_interaction_tool",
                "products_discussed": ", ".join(payload.products),
            },
        )

    def process_chat_interaction(self, payload: ChatInteractionRequest) -> dict[str, Any]:
        if run_agent is None:
            raise RuntimeError("LangGraph agent is unavailable. Check backend dependencies and PYTHONPATH.")
        return run_agent(
            user_input=payload.message,
            mode="chat",
            context={**payload.model_dump(), "hcp_name": payload.hcp_id},
        )

    def process_edit_interaction(self, payload: EditInteractionRequest) -> dict[str, Any]:
        if run_agent is None:
            raise RuntimeError("LangGraph agent is unavailable. Check backend dependencies and PYTHONPATH.")
        return run_agent(
            user_input=f"Edit interaction {payload.interaction_id} for HCP {payload.hcp_id}.",
            mode="form",
            context={**payload.model_dump(), "forced_tool": "edit_interaction_tool"},
        )
