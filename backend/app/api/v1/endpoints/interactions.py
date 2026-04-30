import logging

from fastapi import APIRouter, HTTPException

from app.schemas.interaction import (
    ChatInteractionRequest,
    EditInteractionRequest,
    InteractionActionResponse,
    InteractionHistoryResponse,
    LogInteractionRequest,
)
from app.services.interaction_service import InteractionService

router = APIRouter()
interaction_service = InteractionService()
logger = logging.getLogger(__name__)


@router.post("/log-interaction", response_model=InteractionActionResponse)
def log_interaction(payload: LogInteractionRequest) -> InteractionActionResponse:
    try:
        return interaction_service.log_interaction(payload)
    except Exception as exc:
        logger.exception("log_interaction failed")
        raise HTTPException(status_code=500, detail=f"log_interaction failed: {exc}") from exc


@router.post("/chat-interaction", response_model=InteractionActionResponse)
def chat_interaction(payload: ChatInteractionRequest) -> InteractionActionResponse:
    try:
        return interaction_service.chat_interaction(payload)
    except Exception as exc:
        logger.exception("chat_interaction failed")
        raise HTTPException(status_code=500, detail=f"chat_interaction failed: {exc}") from exc


@router.put("/edit-interaction", response_model=InteractionActionResponse)
def edit_interaction(payload: EditInteractionRequest) -> InteractionActionResponse:
    try:
        return interaction_service.edit_interaction(payload)
    except Exception as exc:
        logger.exception("edit_interaction failed")
        raise HTTPException(status_code=500, detail=f"edit_interaction failed: {exc}") from exc


@router.get(
    "/interaction-history/{hcp_id}",
    response_model=InteractionHistoryResponse,
)
def interaction_history(hcp_id: str) -> InteractionHistoryResponse:
    try:
        return interaction_service.get_interaction_history(hcp_id)
    except Exception as exc:
        logger.exception("interaction_history failed")
        raise HTTPException(status_code=500, detail=f"interaction_history failed: {exc}") from exc
