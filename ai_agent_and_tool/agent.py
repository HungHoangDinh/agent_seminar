import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent
from config import settings
from prompt import SYSTEM_PROMPT

DB_PATH = "ai_agent_and_tool/datas/user.json"
SENDER_EMAIL = "hoangdinhhung20012003@gmail.com"


# --- Tools ---


@tool
def lookup_user(email: str = "", full_name: str = "") -> str:
    """Look up user information by email or full name. Returns matching user details."""
    with open(DB_PATH, encoding="utf-8") as f:
        users = json.load(f)

    email = email.strip().lower()
    full_name = full_name.strip().lower()

    results = []
    for user in users:
        match = False
        if email and email == user.get("email", "").lower():
            match = True
        if full_name and full_name == user.get("full_name", "").lower():
            match = True
        if match:
            results.append(user)

    if not results:
        return "No user found."
    return json.dumps(results, ensure_ascii=False, indent=2)


@tool
def update_user(
    email: str,
    full_name: str = "",
    gender: str = "",
    phone: str = "",
    age: int = None,
    occupation: str = "",
    location: str = "",
    interests: list[str] = None,
) -> str:
    """Update user information by email. Only provided fields will be updated."""
    with open(DB_PATH, encoding="utf-8") as f:
        users = json.load(f)

    for user in users:
        if user["email"].lower() == email.strip().lower():
            if full_name:
                user["full_name"] = full_name
            if gender:
                user["gender"] = gender
            if phone:
                user["phone"] = phone
            if age is not None:
                user["age"] = age
            if occupation:
                user["occupation"] = occupation
            if location:
                user["location"] = location
            if interests is not None:
                user["interests"] = interests

            with open(DB_PATH, "w", encoding="utf-8") as f:
                json.dump(users, f, ensure_ascii=False, indent=2)

            return f"Updated user {email}: {json.dumps(user, ensure_ascii=False)}"

    return f"User {email} not found."


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a specific address with a custom subject and HTML body."""
    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, settings.EMAIL_PASSWORD)
            server.send_message(msg)

        return "Email sent successfully."
    except Exception as e:
        return f"Failed to send email: {e}"


# --- Agent setup ---

_tools = [lookup_user, update_user, send_email]

_llm = ChatGoogleGenerativeAI(
    model=settings.LLM_CHAT_MODEL,
    api_key=settings.LLM_API_KEY,
    temperature=0.7,
   
)

_memory = InMemorySaver()

agent =create_agent(
    model=_llm,
    tools=_tools,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=_memory,
)


def chat(message: str, thread_id: str = "1") -> str:
    """Send a message to the agent and return the response.

    Args:
        message: The user message to send.
        thread_id: Conversation thread ID for memory persistence.
    """
    from langchain.agents import create_agent

    _agent = create_agent(
        model=_llm,
        tools=_tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=_memory,
    )

    result = _agent.invoke(
        {"messages": [HumanMessage(content=message)]},
        config={"configurable": {"thread_id": thread_id}},
    )

    last = result["messages"][-1]
    if isinstance(last.content, list):
        return last.content[0]["text"]
    return last.content
