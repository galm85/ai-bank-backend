from langchain_core.messages import HumanMessage
from agents import chat_agent,banker_agent, AgentState

global_state: AgentState = {
    "messages": [],
    "user": "",
    "tips":""
}

def run_agent(user_input:str)->dict:
    global global_state
    global_state["messages"].append(HumanMessage(content=user_input))

    new_state = chat_agent.invoke(global_state)
    global_state = new_state
    last_msg = global_state["messages"][-1]
    return{
        "response":last_msg.content,
        "history":[msg.content for msg in global_state["messages"]],
        "user":global_state['user']

    }


def save_user_to_state(user_data:dict):
    global global_state
    global_state['user'] = user_data
    global_state = banker_agent.invoke(global_state)
    return{
       "history":[msg.content for msg in global_state["messages"]],
       "user":global_state['user'],
       "tips":global_state['tips']
    }
   

