from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END

from state import State
from agents import StationMaster, Train, Tech, Bus, Taxi, Medical
from nodes import (
    human_node,
    check_exit_condition,
    stationMaster_routing,
    summarizer_node
)

#load_dotenv(override=True)  # Override, so it would use your local .env file
load_dotenv(dotenv_path="C:\Users\yi_li\OneDrive\Desktop\TrainSentinal\TrainSentinal")

def build_graph():
    """
    Build the LangGraph workflow.
    """

    builder = StateGraph(State)

    builder.add_node("human", human_node)
    builder.add_node("StationMaster", StationMaster)  # Use coordinator directly
    builder.add_node("Train", Train)
    builder.add_node("Tech", Tech)
    builder.add_node("Bus", Bus)
    builder.add_node("Taxi", Taxi)
    builder.add_node("Medical", Medical)
    builder.add_node("summarizer", summarizer_node)

    # Edges
    builder.add_edge(START, "human")

    builder.add_conditional_edges(
        "human",
        check_exit_condition,
        {
            "StationMaster": "StationMaster",
            "summarizer": "summarizer"
        }
    )

    builder.add_conditional_edges(
        "StationMaster",
        stationMaster_routing,
        {
            "Train": "Train",
            "summarizer": "summarizer",
            "Tech" : "Tech",
            "Bus" : "Bus",
            "Taxi" : "Taxi",
            "Medical" : "Medical"
        }
    )

    builder.add_edge("Train", "StationMaster")
    builder.add_edge("Tech", "StationMaster")
    builder.add_edge("Bus", "StationMaster")
    builder.add_edge("Taxi", "StationMaster")
    builder.add_edge("Medical", "StationMaster")

    builder.add_edge("summarizer", END)
    return builder.compile()

def main():
    print("=== SINGAPORE train management system ===")
    print("human interaction would start the process, follow by station master and the end point would be the annoucement")

    graph = build_graph()

    print(graph.get_graph().draw_ascii())

    initial_state = State(
        messages=[],
        volley_msg_left=0,
        next_speaker=None
    )

    try:
        graph.invoke(initial_state)
    except KeyboardInterrupt:
        print("\n\nSystem interrupted. Goodbye!")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Ending System...")


if __name__ == "__main__":
    main()
