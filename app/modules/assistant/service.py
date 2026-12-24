import json
import os
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import DATABASE_PATH
from app.core.database import get_connection, initialize_database


DEFAULT_API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o-mini"


def ensure_assistant_storage(db_path=DATABASE_PATH):
    initialize_database(db_path)

    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS assistant_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def get_ai_status():
    """Return whether an online AI provider is configured."""
    return {
        "online_configured": bool(os.getenv("ASTRAOS_AI_API_KEY", "").strip()),
        "model": os.getenv("ASTRAOS_AI_MODEL", DEFAULT_MODEL),
    }


def generate_offline_reply(message):
    text = str(message).strip().lower()

    if not text:
        return "Please type a message so I can help."

    if any(x in text for x in ("hello", "hi", "hey", "namaste")):
        return (
            "Hello! I am AstraOS Assistant. I can help with basic "
            "programming, productivity, and AstraOS features while offline."
        )

    if "time" in text or "date" in text:
        return "Computer date and time: " + datetime.now().astimezone().strftime(
            "%d %b %Y, %I:%M %p %Z"
        )

    if "python" in text:
        return (
            "Python tip: use clear variable names, small functions, and tests. "
            "Example: def add(a, b): return a + b. "
            "I can explain Python basics offline."
        )

    if "file manager" in text or "files" in text:
        return (
            "File Manager supports browsing, search, duplicate detection, "
            "and previewed move or rename operations."
        )

    if "task" in text:
        return (
            "Task Manager supports creating, editing, completing, "
            "searching, and filtering tasks."
        )

    if any(x in text for x in ("system", "cpu", "ram")):
        return (
            "System Monitor shows CPU, memory, disk, battery when supported, "
            "network speed, uptime, and top memory-using processes."
        )

    if "automation" in text or "organize" in text:
        return (
            "Automation Center previews file organization by type. "
            "Files move only after confirmation; it does not delete files."
        )

    if "astraos" in text:
        return (
            "AstraOS is a Windows desktop productivity app with Dashboard, "
            "File Manager, Task Manager, App Launcher, System Monitor, "
            "Automation, and an offline assistant."
        )

    if "help" in text:
        return (
            "Ask me about Python basics, AstraOS modules, tasks, files, "
            "system monitoring, or safe file organization. "
            "Advanced AI needs an optional online provider."
        )

    return (
        "I am in offline mode, so my knowledge is limited. Try asking about "
        "Python, AstraOS, File Manager, Task Manager, System Monitor, "
        "or Automation."
    )


def generate_online_reply(message, db_path=DATABASE_PATH):
    """Call an OpenAI-compatible chat-completions API."""
    api_key = os.getenv("ASTRAOS_AI_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError("Online AI API key is not configured.")

    api_url = os.getenv("ASTRAOS_AI_API_URL", DEFAULT_API_URL).strip()
    model = os.getenv("ASTRAOS_AI_MODEL", DEFAULT_MODEL).strip()

    if not api_url.startswith("https://"):
        raise ValueError("AI API URL must use HTTPS.")

    history = get_chat_history(limit=12, db_path=db_path)

    messages = [{
        "role": "system",
        "content": (
            "You are AstraOS Assistant, a helpful desktop productivity "
            "and programming assistant. Be clear, practical and concise."
        )
    }]

    for item in history:
        messages.append({
            "role": item["role"],
            "content": item["message"]
        })

    messages.append({"role": "user", "content": message})

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0.5
    }).encode("utf-8")

    request = Request(
        api_url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))

        reply = result["choices"][0]["message"]["content"]

        if not isinstance(reply, str) or not reply.strip():
            raise RuntimeError("AI provider returned an empty response.")

        return reply.strip()

    except HTTPError as exc:
        raise RuntimeError(
            f"AI provider returned HTTP error {exc.code}."
        ) from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(
            "Could not connect to the online AI provider."
        ) from exc
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            "AI provider returned an invalid response."
        ) from exc


def send_message(message, db_path=DATABASE_PATH, use_online=None):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    ensure_assistant_storage(db_path)
    clean = message.strip()

    online_enabled = (
        bool(os.getenv("ASTRAOS_AI_API_KEY", "").strip())
        if use_online is None else bool(use_online)
    )

    if online_enabled:
        try:
            reply = generate_online_reply(clean, db_path)
        except Exception:
            reply = generate_offline_reply(clean)
    else:
        reply = generate_offline_reply(clean)

    with get_connection(db_path) as conn:
        conn.execute(
            "INSERT INTO assistant_messages(role, message) VALUES('user', ?)",
            (clean,)
        )
        conn.execute(
            "INSERT INTO assistant_messages(role, message) VALUES('assistant', ?)",
            (reply,)
        )

    return reply


def get_chat_history(limit=100, db_path=DATABASE_PATH):
    ensure_assistant_storage(db_path)

    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT role, message, created_at
            FROM assistant_messages
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [dict(row) for row in reversed(rows)]


def clear_chat_history(db_path=DATABASE_PATH):
    ensure_assistant_storage(db_path)

    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM assistant_messages")

    return True