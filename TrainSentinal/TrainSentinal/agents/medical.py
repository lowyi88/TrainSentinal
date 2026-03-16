from tools import singapore_time, singapore_weather
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import re

def execute_tool(tool_name, content = "No topic"):
    """
    Execute a specific tool and return its output.
    Returns Tool output as string
    """
    tool_name = tool_name.lower().strip()

    if tool_name == "time":
        return singapore_time()
    elif tool_name == "weather":
        return singapore_weather()
    else:
        return f"Unknown tool: {tool_name}"


def Medical(state) -> dict:
    """
    Generate speech for a persona using ReAct workflow with real tool calling.

    Args:
        action_id: annoucement, start
        state: Current conversation state

    Returns:
        Dict with message updates for state
    """

    # Get recent conversation for context
    messages = state.get("messages", [])
    conversation_text = ""
    for msg in messages: 
        conversation_text += f"{msg.get('content', '')}\n"

    # System prompt for ReAct
    system_prompt = f"""you are singapore reliable medical/ ambulances services

You run in a loop of Thought, Action, Observation.
At the end of the loop you output action ID.

Use Thought to achieve the goals set below after lisening to the messages:
-you would respond to the call
-you would treat minor injuries like cut or bruises on the spot   
-for serious injuries, you would report back that patient would need to be ferry to the hospital

Your available actions are:

time:
Returns current time in Singapore

weather:
Returns current weather in Singapore


Example session:

Thought: I should check what time it is to frame my response
Action: time

You will be called again with:
Observation: Time in Singapore now: [Actual time returned after you call the tool, THIS IS NOT THE RIGHT TIME, call Action: time to get the actual time]

You must never try to guess the time Rely on the Observation that you will be called later on for the answers. You MUST NOT answer with those.

You then continue thinking or output:
Message: [Your response in character]
action: action ID


IMPORTANT:
- You can use multiple actions by continuing the loop
- Once you have enough information, output Message: followed by your response 
- Keep your Message concise (1-2 sentences) and in character
- For action ID only respond (StationMaster). 
"""

    # Internal loop for ReAct
    max_iterations = 5  # Prevent infinite loops
    internal_context = f"Recent conversation:\n{conversation_text}\n\nContinue the operation.\n"

    for iteration in range(max_iterations):
        user_prompt = internal_context
        #print(f"Iteration {iteration + 1}/{max_iterations}")

        try:
            llm = ChatOpenAI(model="gpt-5-mini", temperature=1)
            response = llm.invoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ])
            content = response.content.strip()
            #print(f"LLM Response:\n{content}\n")

            # Check if the response contains Message:
            if "Message:" in content:
                # Extract the message
                message_match = re.search(r'Message:\s*(.*)', content, re.DOTALL)
                if message_match:
                    final_message = message_match.group(1).strip()
                    print(f"Final Medical Message: {final_message}")
                    #print(f"=== End of train thought process ===\n")

                    # Return the message to state
                    return {
                        "messages": [{
                            "role": "Medical",
                            "content": f"{final_message}\n\n"
                        }]
                    }

            # Check if the response contains Action:
            if "Action:" in content:
                # Extract the action
                action_match = re.search(r'Action:\s*(\w+)', content)
                if action_match:
                    tool_name = action_match.group(1)
                    #print(f"Executing tool: {tool_name}")

                    # Execute the tool
                    observation = execute_tool(tool_name, content)
                    #print(f"Observation: {observation}")
                    #print("")  # Empty line for readability

                    # Add observation to internal context
                    internal_context += f"\n{content}\n\nObservation: {observation}\n"
                    continue

            # If we get here without action or message, add to context and continue
            internal_context += f"\n{content}\n"

        except Exception as e:
            # Fallback response if LLM fails
            print(e)

    # If we exhausted iterations without getting a Message, provide default
    return {
        "messages": [{
            "role": "Medical",
            "content": f": That’s really interesting."
        }]
    }
