from typing import Literal, TypedDict


class InteractionState(TypedDict, total=False):
    mode: Literal["form", "chat"]
    user_input: str
    context: dict
    intent: str
    selected_tool: str
    tool_args: dict
    tool_result: dict
    history_data: list[dict]
    response: str
