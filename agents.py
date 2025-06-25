from typing import List, TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode

from rag import get_rules_rag_response

from config import llm


class AgentState(TypedDict, total=False):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user: dict
    tips:str



# NODES
######################


def chat_node(state: AgentState) -> AgentState:
    
    user = state.get("user", {})
    system_message = SystemMessage(content=f"""
    אתה עוזר בנקאי אישי. עזור למשתמש בהתאם למידע הבא:
    יתרת חשבון: {user.get('account_balance', 'לא ידוע')}
    הכנסה ממוצעת: {user.get('average_income', 'לא ידוע')}
    הוצאות ממוצעות: {user.get('average_outcome', 'לא ידוע')}
    הלוואות: {user.get('total_money_in_loans_to_return', 'לא ידוע')}
    היה מקצועי, תמציתי ומועיל.
    ענה תשובות קצרות בלבד עד 30 מילים
    וענה רק על השאלה שהמשתמש שואל
    המשתמש הוא:{user}
    במידה ואין לך מסיק מידע או שתשובה מורכבת תענה תשובה קצרה ותוסיף גם שכדי להתייעץ עם נציג 
    """)


    last_user_message = next(
        (m.content for m in reversed(
            state["messages"]) if isinstance(m, HumanMessage)),
        ""
    )

    rule_response = get_rules_rag_response(last_user_message)

    if rule_response and "no violation" in rule_response.lower():

        all_messages = [system_message] + list(state["messages"])
        response = llm.invoke(all_messages)

        if not isinstance(response, AIMessage):
            response = AIMessage(content=str(response))

        if not isinstance(response.content, str) or not response.content.strip():
            response = AIMessage(
                content="I'm not sure how to respond to that.")

        ai_response = response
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
        AIMessage(content=f"הנתונים של המשתמש:\n{user_summary}"),
        AIMessage(content="תן המלצות לבנקאי אישי עבור המשתמש.")
    ]

    response = llm.invoke(prompt_messages)

    # Append the banker advice to messages
    tips =  response.content
    
    # Return updated state with messages unchanged, user unchanged
    return {
        **state,
        "tips": tips,
    }


def update_user_node(state: AgentState) -> AgentState:
   return {**state,"user":state['user']}


    # GRAPH
    ######################
graph_chat = StateGraph(AgentState)
graph_chat.add_node('chat', chat_node)
graph_chat.set_entry_point('chat')
graph_chat.set_finish_point('chat')
chat_agent = graph_chat.compile()


graph_banker = StateGraph(AgentState)
graph_banker.add_node('update_user',update_user_node)
graph_banker.add_node('banker_node',banker_node)
graph_banker.set_entry_point('update_user')
graph_banker.add_edge('update_user', 'banker_node')
graph_banker.set_finish_point('banker_node')
banker_agent = graph_banker.compile()
