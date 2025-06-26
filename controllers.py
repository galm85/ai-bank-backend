from langchain_core.messages import HumanMessage
from agents import chat_agent,banker_agent,auth_agent, AgentState

global_state: AgentState = {
    "messages": [],
    "user": None,
    "tips":"",
}

def run_chat(user_input:str)->dict:
    global global_state
    global_state["messages"].append(HumanMessage(content=user_input))
   
    if global_state['user']:
        new_state = chat_agent.invoke(global_state)
        global_state = new_state
        last_msg = global_state["messages"][-1]
        return{
            "last_message:":last_msg.content,
            "history":[msg.content for msg in global_state["messages"]],
        }
    else:
        return{
            "message:":"Please login",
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
   

def update_user_login_status(user_data:dict,action:str):
    global global_state
    
    if action == 'login':
        global_state['user'] = user_data
        global_state = auth_agent.invoke(global_state)
    else:
        global_state['user'] = None
        global_state = auth_agent.invoke(global_state)        

    return{
        "user":global_state['user']
    }


def get_dashboard_data():
    global global_state

    if global_state['user']:
        global_state = banker_agent.invoke(global_state)
        return {
            "tips":global_state['tips']
        }
    
    else:
        return{
            "error":"somthing happend on the server..."
        }
