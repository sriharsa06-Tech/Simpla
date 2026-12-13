
from urllib import response

import streamlit as st
import requests


from database import (
    initialize_database,
    save_message,
    load_messages,
    clear_messages,
    initialize_memory,
    save_memory,
    load_memories,
    delete_memory,
    register_user,
    authenticate_user
)

initialize_memory()

initialize_database()

# Login state
if "user_id" not in st.session_state:
    st.session_state.user_id = None

if st.session_state.user_id is None:

    st.title("Welcome to simpla")
    st.write("Your personal AI assistant")

    login_tab, signup_tab = st.tabs(["Login", "Create Account"])

    with login_tab:
        st.subheader("Login")
     
        with st.form("login_form"):
            email = st.text_input("Email address")
            password = st.text_input(
                "Password",
                type="password"
            )
            login_button = st.form_submit_button("Login")

            if login_button:
                if not email.strip() or not password:
                    st.error("Please enter your email and password.")
                else:
                    user_id = authenticate_user(email, password)

                    if user_id is not None:
                        st.session_state.user_id = user_id
                        st.rerun()
                    else:
                        st.error("Incorrect email or password.")

    with signup_tab:
        st.subheader("Create your account")

        with st.form("signup_form"):
            new_email = st.text_input("Email address")
            new_password = st.text_input(
                "Create password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            signup_button = st.form_submit_button("Create Account")

            if signup_button:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    try:
                        user_id = register_user(
                            new_email,
                            new_password
                        )

                        st.session_state.user_id = user_id
                        st.success("Account created successfully!")
                        st.rerun()

                    except ValueError as error:
                        st.error(str(error))

    st.stop()


# Current logged-in user
user_id = st.session_state.user_id


# =====================================
# 1. APPLICATION SETTINGS
# =====================================

st.set_page_config(
    page_title="simpla AI",
    page_icon="🤖",
    layout="wide"
)

OLLAMA_URL = "http://localhost:11434"
MODEL = "qwen2.5:1.5b"


SYSTEM_PROMPT = """
You are simpla, a personal AI assistant.

You help with:
- Python and programming
- Data structures and algorithms
- College studies
- AI and machine learning
- Projects and startups
- Career preparation
- Productivity and planning

Explain difficult concepts in simple language.
Give practical examples when useful.
Be accurate and honest.

IMPORTANT:
The following are user-approved saved memories.
Use them when relevant to the user's questions.
Do not invent additional personal information.
Do not claim to remember something that is not provided.

USER'S SAVED MEMORIES:
{memories}
"""


# =====================================
# 2. INITIALIZE DATABASE
# =====================================


initialize_database()

if "messages" not in st.session_state:
    st.session_state.messages = load_messages(user_id)

if st.sidebar.button("Logout"):
    st.session_state.user_id = None
    st.session_state.pop("messages", None)
    st.rerun()


# =====================================
# 3. CUSTOM CSS
# =====================================


st.markdown(
    """
    <style>
    /* 1. Main App Background & Clean Font */
    .stApp {
        background-color: #ffffff;
        color: #1f2937;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* 2. Hide Streamlit Top Bar & Deploy Button for a Cleaner Look */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .stDeployButton {
        display: none;
    }

    /* 3. Center the Main Chat Area (ChatGPT-style narrow column) */
    .block-container {
        max-width: 820px;
        padding-top: 2.5rem;
        padding-bottom: 6rem;
    }

    /* 4. Soft Light-Gray Sidebar (Fixes unreadable dark text & feels modern) */
    [data-testid="stSidebar"] {
        background-color: #f9fafb;
        border-right: 1px solid #e5e7eb;
    }
    [data-testid="stSidebar"] * {
        color: #111827 !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: #e5e7eb;
    }

    /* 5. Main Heading ("Hello! Welcome to simpla.") */
    h1 {
        color: #111827 !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        font-size: 2.2rem !important;
    }

    /* 6. Distinct Chat Bubbles (Subtle pill for User, clean borderless look for AI) */
    [data-testid="stChatMessage"] {
        background-color: transparent;
        padding: 1rem 0.5rem;
        border-radius: 12px;
    }
    /* User message container: soft gray pill bubble */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background-color: #f3f4f6;
        padding: 1rem 1.25rem;
        border-radius: 18px;
        margin-left: 2rem;
    }

    /* 7. Modern Pill-Shaped Chat Input Box at Bottom */
    [data-testid="stBottom"] {
        background-color: #ffffff;
    }
    [data-testid="stChatInput"] {
        border-radius: 26px !important;
        border: 1px solid #d1d5db !important;
        background-color: #f9fafb !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        padding: 4px 10px;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: #111827 !important;
        background-color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)




# =====================================
# 4. CHECK OLLAMA
# =====================================

def check_ollama():

    try:
        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=5
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        installed = [
            model["name"] for model in models
        ]

        return MODEL in installed

    except requests.RequestException:
        return None


# =====================================
# 5. GENERATE AI RESPONSE
# =====================================


def generate_response(messages):

    # Load saved personal memories
    memories = load_memories(user_id)

    memory_text = "\n".join(
        f"- {item['content']}"
        for item in memories
    )

    if not memory_text:
        memory_text = "No saved memories yet."

    # Prepare system instructions
    system_message = SYSTEM_PROMPT.format(
        memories=memory_text
    )

    conversation = [
        {
            "role": "system",
            "content": system_message
        }
    ]

    conversation.extend(messages[-20:])

    # Send request to Ollama
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": MODEL,
            "messages": conversation,
            "stream": False
        },
        timeout=240
    )

    response.raise_for_status()

    # Read AI response
    data = response.json()

    answer = data.get("message", {}).get("content")

    # Validate response
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError(
            "Ollama returned an empty AI response."
        )

    return answer.strip()

# =====================================
# 6. SIDEBAR
# =====================================

with st.sidebar:

    st.markdown("# 🤖 Simpla")

    st.caption("Your Personal AI ssistant")

    st.divider()

    st.markdown("### AI ENGINE")

    st.write("Model: Qwen 2.5 1.5B")

    st.write("Mode: Local AI")

    st.divider()

    st.markdown("### CAPABILITIES")

    st.write("💬 AI Conversations")
    st.write("💻 Coding Help")
    st.write("📚 Study Assistance")
    st.write("🚀 Project Ideas")

    st.divider()

    if st.button(
        "🗑️ Clear conversation",
        use_container_width=True
    ):

        clear_messages()
        st.session_state.messages = []
        st.rerun()

    
st.divider()

st.markdown("### 🧠 PERSONAL MEMORY")

memory_input = st.text_input(
    "What should simpla remember?",
    placeholder="My project is called simpla"
)

if st.button("Save Memory", use_container_width=True):

    if memory_input.strip():
        save_memory(memory_input.strip())
        st.success("Memory saved!")
        st.rerun()

st.markdown("#### Saved Memories")

memories = load_memories(user_id)

if memories:

    for memory in memories:

        st.write("📌 " + memory["content"])

        if st.button(
            "Delete",
            key=f"delete_memory_{memory['id']}"
        ):
            delete_memory(memory["id"])
            st.rerun()

else:

    st.caption("No memories saved yet.")

st.divider()

st.caption("simpla v0.2")



# =====================================
# 7. MAIN DASHBOARD
# =====================================

st.markdown(
    '<div class="main-title">Hello! Welcome to simpla.</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your ideas, questions and projects start here.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# =====================================
# 8. CONNECTION STATUS
# =====================================

status = check_ollama()

if status is None:

    st.error(
        "Ollama is not responding. "
        "Please open Ollama and try again."
    )

elif status is False:

    st.warning(
        f"Model {MODEL} was not found. "
        f"Run: ollama run {MODEL}"
    )

else:

    st.success("Local AI connected successfully!")


# =====================================
# 9. DISPLAY OLD MESSAGES
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =====================================
# 10. CHAT INPUT
# =====================================

prompt = st.chat_input("Ask simpla anything...")

if prompt:

    user_message = {
        "role": "user",
        "content": prompt
    }

    st.session_state.messages.append(user_message)

    save_message(user_id, "user", prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    if status is True:

        with st.chat_message("assistant"):

            with st.spinner("simpla is thinking..."):

                try:

                    answer = generate_response(
                        st.session_state.messages
                    )

                    st.markdown(answer)

                    assistant_message = {
                        "role": "assistant",
                        "content": answer
                    }

                    st.session_state.messages.append(
                        assistant_message
                    )

                    save_message(user_id, "assistant", response)

                except requests.Timeout:

                    st.error(
                        "The model took too long. "
                        "Try a shorter question."
                    )

                except requests.RequestException as error:

                    st.error(f"Connection error: {error}")

                except (KeyError, ValueError):

                    st.error(
                        "Could not read the AI response. "
                        "Please try again."
                    )

    else:

        st.warning(
            "Please start Ollama and check your model installation."
        )
