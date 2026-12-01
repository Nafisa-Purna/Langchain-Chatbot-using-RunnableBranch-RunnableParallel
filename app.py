import json
from pathlib import Path

import streamlit as st

from chatbot import ask

HISTORY_FILE = Path(__file__).parent / "chat_history.json"


def load_data():
    if HISTORY_FILE.exists():
        try:
            data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return [data], 0
            chats = data["chats"] or [[]]
            return chats, min(data["current"], len(chats) - 1)
        except (json.JSONDecodeError, KeyError, TypeError):
            return [[]], 0
    return [[]], 0


def save_data():
    data = {"chats": st.session_state.chats, "current": st.session_state.current}
    HISTORY_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def show_reply(reply):
    st.write(reply["answer"])
    st.info("Summary: " + reply["summary"])
    st.write("Category: " + reply["category"].title())
    st.write(f"Confidence: {reply['confidence']:.0%}")
    st.write("Keywords: " + ", ".join(reply["keywords"]))

st.set_page_config(page_title="The Chatbot", initial_sidebar_state="expanded")
st.title("LangChain Chatbot")

if "chats" not in st.session_state:
    st.session_state.chats, st.session_state.current = load_data()

if st.sidebar.button("New Chat") and st.session_state.chats[st.session_state.current]:
    st.session_state.chats.append([])
    st.session_state.current = len(st.session_state.chats) - 1
    save_data()

if st.sidebar.button("Clear Chat"):
    st.session_state.chats[st.session_state.current] = []
    save_data()

st.sidebar.subheader("Chat History")
for number in range(len(st.session_state.chats)):
    is_current = number == st.session_state.current
    if st.sidebar.button(
        f"Chat {number + 1}",
        key=f"chat_{number}",
        type="primary" if is_current else "secondary",
    ):
        st.session_state.current = number
        save_data()
        st.rerun()

messages = st.session_state.chats[st.session_state.current]
st.caption(f"Chat {st.session_state.current + 1}")

for message in messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.write(message["content"])
        else:
            show_reply(message["content"])

question = st.chat_input("Ask a question")

if question:
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        try:
            result = ask(question)
        except Exception as error:
            st.error(f"Something went wrong: {error}")
        else:
            reply = {
                "answer": result["answer"].answer,
                "summary": result["answer"].summary,
                "confidence": result["answer"].confidence,
                "category": result["category"],
                "keywords": result["keywords"].keywords,
            }
            show_reply(reply)
            messages.append({"role": "assistant", "content": reply})
            save_data()