import logging

from app.schemas.interaction import (
    ChatInteractionRequest,
    EditInteractionRequest,
    InteractionActionResponse,
    InteractionHistoryResponse,
    InteractionRecord,
    LogInteractionRequest,
)
from app.services.agent_client import LangGraphAgentClient

try:
    from db.repository import get_hcp_interactions
except Exception:  # pragma: no cover
    get_hcp_interactions = None


class InteractionService:
    def __init__(self) -> None:
        self.agent_client = LangGraphAgentClient()
        self.logger = logging.getLogger(__name__)

    def log_interaction(self, payload: LogInteractionRequest) -> InteractionActionResponse:
        self.logger.info("log_interaction called for hcp=%s", payload.hcp_name)
        agent_result = self.agent_client.process_log_interaction(payload)
        interaction = agent_result.get("tool_result", {}).get("interaction", {})
        return InteractionActionResponse(
            success=True,
            message="Interaction logged successfully.",
            ai_response=str(agent_result.get("response", "")),
            interaction_id=interaction.get("id"),
        )

    def chat_interaction(self, payload: ChatInteractionRequest) -> InteractionActionResponse:
        self.logger.info("chat_interaction called for hcp_id=%s", payload.hcp_id)
        agent_result = self.agent_client.process_chat_interaction(payload)
        return InteractionActionResponse(
            success=True,
            message="Chat interaction processed.",
            ai_response=str(agent_result.get("response", "")),
            interaction_id=agent_result.get("tool_result", {}).get("interaction", {}).get("id"),
        )

    def edit_interaction(self, payload: EditInteractionRequest) -> InteractionActionResponse:
        self.logger.info("edit_interaction called for id=%s", payload.interaction_id)
        agent_result = self.agent_client.process_edit_interaction(payload)
        return InteractionActionResponse(
            success=True,
            message="Interaction updated successfully.",
            ai_response=str(agent_result.get("response", "")),
            interaction_id=payload.interaction_id,
        )

    def get_interaction_history(self, hcp_id: str) -> InteractionHistoryResponse:
        if get_hcp_interactions is None:
            return InteractionHistoryResponse(hcp_id=hcp_id, items=[])
        rows = get_hcp_interactions(hcp_id)
        items = [
            InteractionRecord(
                interaction_id=row["id"],
                hcp_id=hcp_id,
                type="log",
                content=row["summary"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
        return InteractionHistoryResponse(hcp_id=hcp_id, items=items)
