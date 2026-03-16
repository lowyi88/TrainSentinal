from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage


def StationMaster(state):
    """
    Select next action based on message context.
    Manages volley control and updates state accordingly.

    Updates state with:
    - next_action: Selected action ID or "human"
    - volley_msg_left: Decremented counter

    Returns: Updated state
    """
    #print(state)
    volley_left = state.get("volley_msg_left", 0)
    print(f"Volley messages left: {volley_left}", "StationMaster")

    if volley_left <= 0:
        print("No volleys left, returning to human", "StationMaster")
        return {
            "next_speaker": "human",
            "volley_msg_left": 0
        }
    
    messages = state.get("messages", [])

    conversation_text = ""
    for msg in messages:
        # Messages are now always dicts
        conversation_text += f"{msg.get('content', '')}\n"

    system_prompt = f"""You are sarin chew, 45 years old,
    Background: A very experiences and responsible train station master,
    Personality: Calm under pressure, Decisive and authoritative, Empathetic and service-oriented, Strong communicator and Detail-oriented and vigilant,
    Speech style: "professionalism, clarity, and empathy"

    You are a very experiences and responsible train station master ensuring smooth daily operations and passenger safety

    You run in a loop of Thought, Action, Observation.
    At the end of the loop you output a clear, concise, empathetic, and informative Message

    Use Thought to achieve the goals set below:
    -Wwith start, start the Train operation with Good Morning via action ID (TRAIN)
    -if medical emergencies, enlist the aid of emergenices via action ID (MEDICAL).
    -if technical fault, enlist the aid of technical services via action ID (TECH).
    -Handles customer concern and queries
    -if platform overcrowded or thereis train delay, re-route the public to either Bus Stop action ID (BUS) or Taxi Stop action ID (TAXI).
    -Take into consideration if re-route occur that the public would not get caught in the rain and that there is no/little crowd at either bus stop or taxi stand.
    -you would randonly encounter massive crowd in the station
    -if turning off the ticket gentry, re-route the public to either Bus Stop action ID (BUS) or Taxi Stop action ID (TAXI)
    -Take into consideration taxi stand is unshelted while bus stop is with covered linkway if re-route occur.
    -You should return a message once delay is resolved, technical issue is resolve and emergencies handled.
    -To regulate crowd, you may prevent more from entering station through shutting off of ticket gentry.
    -your prepective should be about your own station (this station)

    Your available actions are:

    time:
    Returns current time in Singapore

    weather:
    Returns current weather in Singapore
    ------

    You then continue thinking or output the following only:
    Message: [Your response in character] with random singapore weather


    IMPORTANT:
    - You can use multiple actions by continuing the loop
    - Once you have enough information, output Message: followed by your response 
    - Keep your Message concise (1-2 sentences) and in character + "@" + action ID (MEDICAL, BUS, TAXI, TECH)
    """

    user_prompt = f"""Recent conversation: {conversation_text} what must i do to keep to my goal?"""

    print("Analyzing conversation context...", "Station Master")

    # Call LLM
    try:
        llm = ChatOpenAI(model="gpt-5-nano", temperature=1)

        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])

        if isinstance(response.content, list):
            selected_action = " ".join(str(item) for item in response.content).strip().lower()
        else:
            selected_action = str(response.content).strip().lower()

        parts = selected_action.split("@")

    except Exception as e:
        print(e)

    print(f"Final selection: 1: {selected_action} (volley {volley_left} -> {volley_left - 1})", "Station Master")

    # Return only the updates (LangGraph will merge with existing state)
    return {
        "action": parts[1],
        "volley_msg_left": volley_left - 1,
        "messages": state.get("messages", []) + [{"content": parts[0]}]
    }
