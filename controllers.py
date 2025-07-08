from langchain_core.messages import HumanMessage
from agents import chat_agent,banker_agent,auth_agent, AgentState

global_state: AgentState = {
    "messages": [],
    "user": None,
    "tips":"",
}

def run_chat(user_input:str,user:dict)->dict:
    global global_state
    global_state["messages"].append(HumanMessage(content=user_input))
    global_state['user'] = user

    global_state = auth_agent.invoke(global_state)
    global_state = chat_agent.invoke(global_state)
    last_msg = global_state["messages"][-1]
    return{
        "last_message":last_msg.content,
        "history":[msg.content for msg in global_state["messages"]],
    }

# def save_user_to_state(user_data:dict):
#     global global_state
#     global_state['user'] = user_data
#     global_state = banker_agent.invoke(global_state)
#     return{
#        "history":[msg.content for msg in global_state["messages"]],
#        "user":global_state['user'],
#        "tips":global_state['tips']
#     }
   

# def update_user_login_status(user_data:dict,action:str):
#     global global_state
    
#     if action == 'login':
#         global_state['user'] = user_data
#         global_state = auth_agent.invoke(global_state)
#     else:
#         global_state['user'] = None
#         global_state = auth_agent.invoke(global_state)        

#     return{
#         "user":global_state['user']
#     }


def get_dashboard_data(user):
    global global_state

    if user:
        global_state["user"] = user
        global_state = auth_agent.invoke(global_state)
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
