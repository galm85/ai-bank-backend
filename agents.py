from typing import List, TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode

from rag import get_rules_rag_response, get_bank_info_response

from config import llm


class AgentState(TypedDict, total=False):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user: dict | None
    tips:str



# NODES
######################
def chat_node(state: AgentState) -> AgentState:
    
    user = state.get("user", None)
    
    last_user_message = next(
        (m.content for m in reversed(
            state["messages"]) if isinstance(m, HumanMessage)),
        ""
    )

    user_summary = f"""
    שם: {user.get("name", "")}
    יתרת חשבון: {user.get("account_balance", 0)}
    הכנסה ממוצעת: {user.get("average_income", 0)}
    הוצאות ממוצעות: {user.get("average_outcome", 0)}
    הלוואות להחזר: {user.get("total_money_in_loans_to_return", 0)}
    """

    query = f"""
    פרטי המשתמש:
    {user_summary}

    שאלת המשתמש:
    {last_user_message}
    """

    rule_response = get_rules_rag_response(last_user_message)

    if rule_response and "אין הפרה" in rule_response.lower():

        answer = get_bank_info_response(query)
        ai_response = AIMessage(content=answer)
    else:
        ai_response = AIMessage(content=rule_response)

    update_messages = list(state['messages']) + [ai_response]
    return {**state,"messages": update_messages}


def banker_node(state: AgentState) -> AgentState:
    user = state.get("user", {})
    banker_system_message = SystemMessage(content="""
    אתה בנקאי אישי. תן המלצות פיננסיות לפי הנתונים של המשתמש: יתרת חשבון, הכנסה ממוצעת, הוצאות ממוצעות, והלוואות קיימות.
    - אם יש לו הרבה כסף בחשבון ואין הלוואות, הצע השקעות.
    - אם יש לו הלוואות גבוהות, הצע תוכנית פירעון.
    - היה מקצועי, תמציתי ומועיל.
    """)

    # Create a user summary string for the LLM
    user_summary = f"""
    יתרת חשבון: {user.get('account_balance', 0)}
    הכנסה ממוצעת: {user.get('average_income', 0)}
    הוצאות ממוצעות: {user.get('average_outcome', 0)}
    סך כל ההלוואות שיש להחזיר: {user.get('total_money_in_loans_to_return', 0)}
    """

    prompt_messages = [
        banker_system_message,
        HumanMessage(content=f"""הנתונים של המשתמש:
        {user_summary}
        תן המלצות לבנקאי אישי עבור המשתמש.""")  
    ]

    response = llm.invoke(prompt_messages)

    # Append the banker advice to messages
    tips =  response.content
    # Return updated state with messages unchanged, user unchanged
    return {
        **state,
        "tips": tips,
    }


def set_user_node(state:AgentState) -> AgentState:
    user = state.get("user", None)
    print(user)
    if not user:
        # logout
        return {"user":None,"messages":[],"tips":""}
        
    #login 
    return {"messages":[],"user":user,"tips":""}


# GRAPHS
######################


# Chat Graph
graph_chat = StateGraph(AgentState)
graph_chat.add_node('chat', chat_node)
graph_chat.add_node('set_user_node', set_user_node)

graph_chat.set_entry_point('set_user_node')
graph_chat.add_edge('set_user_node', 'chat')
graph_chat.set_finish_point('chat')

chat_agent = graph_chat.compile()


# Banker graph
graph_banker = StateGraph(AgentState)
graph_banker.add_node('banker_node',banker_node)
graph_banker.add_node('set_user_node', set_user_node)

graph_banker.set_entry_point('set_user_node')
graph_banker.add_edge('set_user_node', 'banker_node')
graph_banker.set_finish_point('banker_node')

banker_agent = graph_banker.compile()


# graph_auth = StateGraph(AgentState)
# graph_auth.add_node('update_user_status', update_user_log_status_node)
# graph_auth.set_entry_point('update_user_status')
# graph_auth.set_finish_point('update_user_status')
# auth_agent = graph_auth.compile()