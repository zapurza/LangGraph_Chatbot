from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage
from dotenv import load_dotenv
from typing import TypedDict, Literal, Annotated
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages

load_dotenv()

model = ChatOpenAI(
    model="gpt-4o-mini"
)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    
def chat_node(state: ChatState):
    # Prompt from the user
    message = state['messages']
    
    # Response from llm
    response = model.invoke(message)
    
    # Updating messages
    return {'messages': [response]}

# checkpointer
checkpointer = InMemorySaver()

# Graph
graph = StateGraph(ChatState)

# Nodes
graph.add_node('chat_node', chat_node)

# Edges
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

# Compile
chatbot = graph.compile(checkpointer=checkpointer)





    
    

