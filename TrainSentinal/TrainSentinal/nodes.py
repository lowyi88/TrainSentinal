from typing import Literal
from state import State
from agents import summarizer


def human_node(state: State) -> dict:
    """
    Human input node - gets user input and sets volley count.
    """
    user_input = input("\nYou: ").strip()
    
    human_message = {
        "role": "user",
        "content": f"You: {user_input}"
    }

    # Copy existing messages and append the new one
    messages = state.get("messages", []).copy()
    messages.append(human_message)

    return {
        "messages": messages,
        "volley_msg_left": 5
    }


def check_exit_condition(state: State) -> Literal["summarizer","StationMaster"]:
    """
    Check if user typed 'exit' to end conversation.
    """
    messages = state.get("messages", [])
    if messages:
        last_message = messages[-1]
        content = last_message.get("content", "")

        if "exit" in content.lower():
            return "summarizer"

    return "StationMaster"

def stationMaster_routing(state: State) -> Literal["Train","Bus","Taxi","Medical","StationMaster"]:
    """
    Route from StationMaster based on volley count.
    """
    volley_left = state.get("volley_msg_left", 0)
    action = state.get("action", 0)

    if volley_left > 0:
        if action.lower() == "tech" :
            return "Tech"
        elif action.lower() == "bus" :
            return "Bus"
        elif action.lower() == "taxi" :
            return "Taxi"
        elif action.lower() == "medical" :
            return "Medical"
        else:
            return "Train"
    else:
        return "summarizer"
    
def summarizer_node(state: State) -> dict:
    """
    Summarizer node - generates and displays conversation summary.
    """
    print("\n=== CONVERSATION ENDING ===\n")

    # Generate and print summary
    summary = summarizer(state)
    print(summary)
    print("\nThank you! Let's start another operation next time!")

    return {}  # Empty update to end
