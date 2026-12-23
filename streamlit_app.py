import asyncio
import logging
import os
from datetime import datetime
from uuid import uuid4

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Minion · Nexora AI Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

ROLES = ("employee", "support_staff", "admin")

ROLE_LABELS = {
    "employee": "Employee",
    "support_staff": "Support staff",
    "admin": "Admin",
}

AGENT_LABELS = {
    "db_agent": ("Database", "🗄️"),
    "rag_agent": ("Company policies", "📄"),
    "operation_agent": ("Operations", "🎫"),
}

EXAMPLES = [
    ("Company policy", "What is the annual leave policy?"),
    ("Customers & orders", "Which customers placed the most orders?"),
    ("Revenue", "What is total revenue per department excluding cancelled orders?"),
    ("Support ticket", "Create a support ticket for customer 1 about a late delivery"),
]

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 6rem;
        max-width: 880px;
    }

    .hero {
        padding: 0.75rem 0 1.25rem;
    }

    .hero-eyebrow {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        color: #6C5CE7;
    }

    .hero h1 {
        margin: 0.35rem 0 0.45rem;
        font-size: 2.05rem;
        line-height: 1.15;
        font-weight: 750;
        letter-spacing: -0.02em;
    }

    .hero p {
        margin: 0;
        color: #6B687A;
        font-size: 1rem;
    }

    .agent-pill {
        display: inline-block;
        margin: 0.35rem 0.3rem 0.1rem 0;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        background: #F1EEFF;
        color: #4B3FD6;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.01em;
    }

    .approval-badge {
        display: inline-block;
        margin-top: 0.35rem;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
    }

    .approval-badge.approved {
        background: #E7F8EF;
        color: #117A4B;
    }

    .approval-badge.rejected {
        background: #FDECEC;
        color: #B42318;
    }

    div[data-testid="stSidebar"] .brand {
        font-size: 1.15rem;
        font-weight: 750;
        letter-spacing: -0.01em;
    }

    div[data-testid="stSidebar"] .brand-sub {
        margin-top: 0.15rem;
        color: #6B687A;
        font-size: 0.82rem;
    }

    [data-testid="stChatMessage"] {
        padding: 0.35rem 0;
    }

    .stButton > button {
        border-radius: 10px;
    }
</style>
"""


@st.cache_resource(show_spinner="Starting Minion…")
def get_supervisor():
    from minion.agents.supervisor_agent.supervisor_agent import SupervisorAgent

    return SupervisorAgent()


def run_async(coro):
    return asyncio.run(coro)


def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid4())

    if "pending_approval" not in st.session_state:
        st.session_state.pending_approval = None

    if "queued_prompt" not in st.session_state:
        st.session_state.queued_prompt = None

    if "role" not in st.session_state:
        env_role = os.getenv("USER_ROLE", "employee")
        st.session_state.role = env_role if env_role in ROLES else "employee"

    if "role_widget" not in st.session_state:
        st.session_state.role_widget = st.session_state.role


def start_new_conversation() -> None:
    st.session_state.messages = []
    st.session_state.thread_id = str(uuid4())
    st.session_state.pending_approval = None
    st.session_state.queued_prompt = None


def queue_prompt(prompt: str) -> None:
    st.session_state.queued_prompt = prompt


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand">🤖 Minion</div>
            <div class="brand-sub">Nexora Technologies · AI supervisor</div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

        st.markdown("#### Session")
        selected_role = st.selectbox(
            "Acting as",
            options=ROLES,
            format_func=lambda role: ROLE_LABELS[role],
            key="role_widget",
            help="Controls access to support ticket operations.",
        )
        st.session_state.role = selected_role
        os.environ["USER_ROLE"] = selected_role

        if selected_role == "employee":
            st.caption("Employees can query company data and policies, but cannot perform ticket operations.")
        else:
            st.caption("Support ticket creation still requires your approval before it runs.")

        st.button(
            "＋ New conversation",
            on_click=start_new_conversation,
            use_container_width=True,
        )
        st.caption(f"Thread · `{st.session_state.thread_id[:8]}`")

        st.divider()
        st.markdown("#### Connected agents")
        st.markdown(
            """
            - 🗄️ **Database** — customers, orders, employees, payments
            - 📄 **Policies** — HR and company handbook (RAG)
            - 🎫 **Operations** — support tickets (human approval)
            """
        )


def render_header() -> None:
    if st.session_state.messages:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-eyebrow">Minion</div>
                <h1>Nexora AI Assistant</h1>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-eyebrow">Minion · Nexora Technologies</div>
                <h1>How can I help you today?</h1>
                <p>Ask about company policies, customers, orders, payments or support tickets.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def agent_pills(tasks: list[dict]) -> str:
    seen = []
    for task in tasks:
        agent = task.get("agent")
        if agent and agent not in seen:
            seen.append(agent)

    if not seen:
        return ""

    pills = []
    for agent in seen:
        label, icon = AGENT_LABELS.get(agent, (agent, "•"))
        pills.append(f'<span class="agent-pill">{icon} {label}</span>')

    return f'<div>{"".join(pills)}</div>'


def render_agent_trace(message: dict) -> None:
    tasks = message.get("tasks") or []
    results = message.get("results") or []

    if not tasks and not results:
        return

    pills = agent_pills(tasks)
    if pills:
        st.markdown(pills, unsafe_allow_html=True)

    with st.expander("Agent trace", expanded=False):
        for index, task in enumerate(tasks, start=1):
            label, icon = AGENT_LABELS.get(task.get("agent"), (task.get("agent"), "•"))
            st.markdown(f"**Step {index} · {icon} {label}**")
            st.caption(task.get("instruction", ""))

        for result in results:
            agent = result.get("agent")
            label, icon = AGENT_LABELS.get(agent, (agent, "•"))
            st.markdown(f"**{icon} {label} output**")
            st.markdown(result.get("output", ""))


def apply_result(supervisor, result: dict) -> None:
    approval = supervisor.get_interrupt(result)

    if approval is not None:
        actions = approval.get("action_requests", [])
        names = ", ".join(f"`{action.get('name', 'tool')}`" for action in actions)
        approval_id = uuid4().hex

        st.session_state.pending_approval = {
            "id": approval_id,
            "actions": actions,
        }
        st.session_state.messages.append(
            {
                "role": "assistant",
                "kind": "approval",
                "id": approval_id,
                "content": f"I need your approval before I can run {names or 'this action'}.",
                "actions": actions,
                "ts": datetime.now().strftime("%H:%M"),
            }
        )
        return

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": supervisor.get_answer(result),
            "tasks": result.get("tasks") or [],
            "results": result.get("results") or [],
            "ts": datetime.now().strftime("%H:%M"),
        }
    )


def submit_prompt(supervisor, prompt: str) -> None:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
            "ts": datetime.now().strftime("%H:%M"),
        }
    )
    os.environ["USER_ROLE"] = st.session_state.role

    with st.spinner("Minion is thinking…"):
        try:
            result = run_async(
                supervisor.run_turn(prompt, st.session_state.thread_id)
            )
            apply_result(supervisor, result)
        except Exception as exc:
            logger.exception("Workflow failed")
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "is_error": True,
                    "content": f"Unable to complete that request.\n\n`{type(exc).__name__}: {exc}`",
                    "ts": datetime.now().strftime("%H:%M"),
                }
            )


def resolve_approval(supervisor, message: dict, approved: bool) -> None:
    decisions = []

    for _ in message.get("actions", []):
        if approved:
            decisions.append({"type": "approve"})
        else:
            decisions.append(
                {
                    "type": "reject",
                    "message": "Action rejected. Do not retry.",
                }
            )

    message["decision"] = "approved" if approved else "rejected"
    st.session_state.pending_approval = None
    os.environ["USER_ROLE"] = st.session_state.role

    with st.spinner("Continuing…"):
        try:
            result = run_async(
                supervisor.resume_turn(st.session_state.thread_id, decisions)
            )
            apply_result(supervisor, result)
        except Exception as exc:
            logger.exception("Approval resume failed")
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "is_error": True,
                    "content": f"Unable to complete that request.\n\n`{type(exc).__name__}: {exc}`",
                    "ts": datetime.now().strftime("%H:%M"),
                }
            )


def render_approval_message(supervisor, message: dict) -> None:
    st.markdown(message.get("content", "Approval required."))

    for action in message.get("actions", []):
        st.markdown(f"**Tool:** `{action.get('name', 'unknown')}`")
        args = action.get("args") or {}
        if args:
            st.json(args, expanded=True)

    decision = message.get("decision")
    pending = st.session_state.pending_approval
    is_pending = pending is not None and pending.get("id") == message.get("id")

    if decision == "approved":
        st.markdown(
            '<span class="approval-badge approved">Approved</span>',
            unsafe_allow_html=True,
        )
        return

    if decision == "rejected":
        st.markdown(
            '<span class="approval-badge rejected">Rejected</span>',
            unsafe_allow_html=True,
        )
        return

    if not is_pending:
        return

    col_approve, col_reject = st.columns(2)
    approve = col_approve.button(
        "Approve",
        type="primary",
        use_container_width=True,
        key=f"approve_{message['id']}",
    )
    reject = col_reject.button(
        "Reject",
        use_container_width=True,
        key=f"reject_{message['id']}",
    )

    if approve or reject:
        resolve_approval(supervisor, message, approved=approve)
        st.rerun()


def render_messages(supervisor) -> None:
    for message in st.session_state.messages:
        role = message["role"]
        avatar = "🧑‍💻" if role == "user" else "🤖"

        with st.chat_message(role, avatar=avatar):
            if message.get("kind") == "approval":
                render_approval_message(supervisor, message)
            elif message.get("is_error"):
                st.error(message.get("content", "Something went wrong."))
            else:
                st.markdown(message.get("content", ""))
                if role == "assistant":
                    render_agent_trace(message)

            if message.get("ts"):
                st.caption(message["ts"])


def render_examples() -> None:
    st.markdown("#### Try asking")
    columns = st.columns(2)

    for index, (label, prompt) in enumerate(EXAMPLES):
        column = columns[index % 2]
        with column:
            st.button(
                f"{label}  ·  {prompt}",
                key=f"example_{index}",
                on_click=queue_prompt,
                args=(prompt,),
                use_container_width=True,
            )


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    init_state()
    render_sidebar()

    try:
        supervisor = get_supervisor()
    except Exception as exc:
        render_header()
        st.error("Minion could not start because its configuration is incomplete.")
        st.code(f"{type(exc).__name__}: {exc}", language="text")
        st.info(
            "Check the values in your `.env` file (database credentials, "
            "OpenRouter / Groq model settings and the Chroma vector store)."
        )
        return

    queued_prompt = st.session_state.queued_prompt
    if queued_prompt and st.session_state.pending_approval is None:
        st.session_state.queued_prompt = None
        submit_prompt(supervisor, queued_prompt)
        st.rerun()

    render_header()
    render_messages(supervisor)

    if not st.session_state.messages:
        render_examples()

    prompt = st.chat_input(
        "Ask Minion about policies, customers, orders or support tickets…",
        disabled=st.session_state.pending_approval is not None,
    )

    if prompt:
        submit_prompt(supervisor, prompt)
        st.rerun()


if __name__ == "__main__":
    main()
