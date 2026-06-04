import streamlit as st
from langgraph_backend import chatbot, model
from langchain_core.messages import HumanMessage
import uuid

# ************************* Utility Functions **********************

def generate_thread_id():
    return str(uuid.uuid4())

def new_chat():
    st.session_state['thread_id'] = generate_thread_id()
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
    
def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'][thread_id] = "New Chat" 
        
def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable': {'thread_id': thread_id}}).values.get('messages', [])

def generate_conversation_topic(user_input):
    response = model.invoke(f"""
        Generate a short conversation title in maximum 3 words.

        Conversation:
        {user_input}
        """
    )
    return response.content.strip()
    
 
# ************************* Session State ***************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()
    
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = {}
    
add_thread(st.session_state['thread_id'])

# ************************* Sidebar UI ******************************

st.sidebar.title('LangGraph Bot')

if st.sidebar.button("New Chat"):
    new_chat()

st.sidebar.header('My Conversations')

for thread_id, topic in reversed(
    list(st.session_state['chat_threads'].items())
):

    if st.sidebar.button(topic, key=thread_id):

        st.session_state['thread_id'] = thread_id

        conversation = load_conversation(thread_id)

        temp_messages = []

        for message in conversation:

            if isinstance(message, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'

            temp_messages.append({
                'role': role,
                'content': message.content
            })

        st.session_state['message_history'] = temp_messages

        st.rerun()

# ************************* Chat History ***************************

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# ************************* User Input ******************************

user_input = st.chat_input("Type here...")

if user_input:
    
    if st.session_state['chat_threads'][st.session_state['thread_id']] == "New Chat":
        topic = generate_conversation_topic(user_input)
        st.session_state['chat_threads'][st.session_state['thread_id']] = topic
        

    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    with st.chat_message('user'):
        st.text(user_input)

    CONFIG = {
        'configurable': {
            'thread_id': st.session_state['thread_id']
        }
    }

    with st.chat_message('assistant'):

        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            )
            if hasattr(message_chunk, "content")
            and message_chunk.content
        )

    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai_message
    })