from typing import List,TypedDict,Annotated,Sequence
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, AIMessage,ToolMessage
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END,START
from langgraph.prebuilt import ToolNode

from rag import get_rules_rag_response

from config import llm


class AgentState(TypedDict):
    messages:Annotated[Sequence[BaseMessage],add_messages]
    name:str


system_message = SystemMessage(content="You are a helpful assistant.")

# NODES
######################
def chat_node(state:AgentState) -> AgentState:

    last_user_message = next(
        (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
        ""
    )

    rule_response = get_rules_rag_response(last_user_message)

    if rule_response and "no violation" in rule_response.lower():

        all_messages = [system_message] + list(state["messages"])
        response = llm.invoke(all_messages)

        if not isinstance(response, AIMessage):
            response = AIMessage(content=str(response))

        if not isinstance(response.content, str) or not response.content.strip():
            response = AIMessage(content="I'm not sure how to respond to that.")

        ai_response = response
    else:
          ai_response = AIMessage(content=rule_response)

    update_messages =  list(state['messages']) + [ai_response]
    return {"messages":update_messages}


# GRAPH
######################
graph = StateGraph(AgentState)
graph.add_node('chat',chat_node)

graph.set_entry_point('chat')
graph.set_finish_point('chat')

app = graph.compile()


conversation_state: AgentState = {
    "messages": [],
    "name": "Gal"
}




