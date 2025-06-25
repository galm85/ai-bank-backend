from langchain_core.messages import HumanMessage
from agents import app, conversation_state, AgentState


def run_agent(user_input:str)->dict:
    global conversation_state

    conversation_state["messages"].append(HumanMessage(content=user_input))

    new_state = app.invoke(conversation_state)
    conversation_state = new_state
    last_msg = conversation_state["messages"][-1]
    return{
        "response":last_msg.content,
        "history":[msg.content for msg in conversation_state["messages"]]
    }