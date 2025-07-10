from langchain_core.messages import HumanMessage
from agents import chat_agent,banker_agent, AgentState

global_state: AgentState = {
    "messages": [],
    "user": None,
    "tips":"",
}

def run_chat(user_input:str,user:dict)->dict:
    global global_state
    
    global_state["messages"].append(HumanMessage(content=user_input))
    global_state['user'] = user

    global_state = chat_agent.invoke(global_state)
    last_msg = global_state["messages"][-1]
    
    return{
        "last_message":last_msg.content,
        "history":[msg.content for msg in global_state["messages"]],
    }


def get_dashboard_data(user):
    global global_state

    if user:
        global_state["user"] = user
        global_state = banker_agent.invoke(global_state)
        return {
            "tips":global_state['tips']
        }
    
    else:
        return{
            "error":"somthing happend on the server..."
        }


def auth_user(user_id):
        from data import users;
        user = next((u for u in users if u["id"] == user_id), None)
        if(user):
             return user
        return False
