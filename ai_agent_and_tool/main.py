import uuid

import streamlit as st

from agent import chat

st.set_page_config(page_title="AI Agent")
st.title("AI Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "100"
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.text_input("Thread ID", value=st.session_state.thread_id, key="thread_id_input")
    if st.button("New Thread", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input():
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = chat(prompt, thread_id=st.session_state.thread_id)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
