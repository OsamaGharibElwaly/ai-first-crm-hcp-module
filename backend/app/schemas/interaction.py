from pydantic import BaseModel, ConfigDict, Field


class LogInteractionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    hcp_id: str = Field(..., min_length=1, alias="hcpId")
    hcp_name: str = Field(..., min_length=1, alias="hcpName")
    date: str = Field(..., min_length=1)
    notes: str = Field(..., min_length=1)
    products: list[str] = Field(default_factory=list)
    outcome: str = Field(..., min_length=1)


class ChatInteractionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    hcp_id: str = Field(..., min_length=1, alias="hcpId")
    message: str = Field(..., min_length=1)
    context: str | None = None


class EditInteractionRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    interaction_id: str = Field(..., min_length=1, alias="interactionId")
    hcp_id: str = Field(..., min_length=1, alias="hcpId")
    notes: str | None = None
    products: list[str] | None = None
    outcome: str | None = None


class InteractionRecord(BaseModel):
    interaction_id: str
    hcp_id: str
    type: str
    content: str
    created_at: str


class InteractionHistoryResponse(BaseModel):
    hcp_id: str
    items: list[InteractionRecord]


class InteractionActionResponse(BaseModel):
    success: bool
    message: str
    ai_response: str | None = None
    interaction_id: str | None = None
