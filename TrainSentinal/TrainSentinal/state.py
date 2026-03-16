from typing import TypedDict, Optional


class State(TypedDict):
    """
    Overall state of the entire LangGraph system.
    """
    messages: str  # Simple string
    volley_msg_left: int
    action: Optional[str]
    
