import uuid

import streamlit as st

from agent import chat, resume, graph

st.set_page_config(page_title="Flight Search Agent")
st.title("Flight Search Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "100"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "waiting_resume" not in st.session_state:
    st.session_state.waiting_resume = False

with st.sidebar:
    st.text_input("Thread ID", value=st.session_state.thread_id, key="thread_id_input")
    if st.button("New Thread", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.session_state.waiting_resume = False
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input():
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching..."):
            if st.session_state.waiting_resume:
                response = resume(prompt, thread_id=st.session_state.thread_id)
            else:
                response = chat(prompt, thread_id=st.session_state.thread_id)

        st.markdown(response)

        # Check if graph still has pending nodes (interrupted)
        state = graph.get_state(
            config={"configurable": {"thread_id": st.session_state.thread_id}}
        )
        if state.next:
            # Graph is interrupted, waiting for user input
            st.session_state.waiting_resume = True
        else:
            # Graph completed, reset for next conversation
            st.session_state.waiting_resume = False
            st.session_state.thread_id = str(uuid.uuid4())[:8]

    st.session_state.messages.append({"role": "assistant", "content": response})
