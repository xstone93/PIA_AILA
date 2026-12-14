"""Export only the visible transcript, never activity instructions or session IDs."""
from datetime import datetime, timezone
import re

import streamlit as st

from content_registry import IMAGE
from timing import message_time, show_message_timestamp
from app_version import APP_VERSION, version_label


def chat_markdown(activity, state, participant_code=None):
    role = activity.get("role", "Assistant")
    participant = participant_code or state.get("participant_code") or "Nicht hinterlegt"
    participant = " ".join(str(participant).splitlines())
    lines = [f"# {activity.get('activity_name', 'Chat')}", "",
             f"Agent: {role}", "",
             f"Softwareversion beim Sitzungsstart: {version_label(activity.get('app_version'))}", "",
             f"Exportiert mit Softwareversion: {APP_VERSION}", "",
             f"Studienteilnehmer-ID: {participant}", "",
             f"Exportiert (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}", "",
             "Zeitzone der Nachrichten: Europe/Vienna (CET/CEST)", "",
             "Abbildungen werden als Textverweise exportiert.", ""]
    markers = {}
    for marker in state.get("task_markers", []):
        markers.setdefault(marker["message_index"], []).append(marker.get("task_title", ""))
    messages = state.get("messages", [])
    for index in range(len(messages) + 1):
        for title in markers.get(index, []):
            lines.extend([f"## {title}", ""])
        if index == len(messages):
            break
        message = messages[index]
        speaker = "User" if message["role"] == "user" else role
        content = message.get("content", "")
        if message.get("type") == "image":
            match = IMAGE.fullmatch(content)
            content = f"_Abbildung: {match.group(1) or 'Bild'}_" if match else "_Abbildung im Chat_"
        else:
            content = IMAGE.sub(lambda match: f"_Abbildung: {match.group(1) or 'Bild'}_", content)
            if message.get("type") == "bold":
                content = f"**{content}**"
        previous = messages[index - 1] if index and index not in markers else None
        if show_message_timestamp(message, previous):
            lines.extend([f"**{speaker}:** _{message_time(message.get('timestamp'))}_ · Version: {version_label(message.get('app_version'))}", ""])
        lines.extend([content, ""])
    return "\n".join(lines).rstrip() + "\n"


def render_chat_download(activity, state, key="download_chat", *, participant_code=None, disabled=False):
    filename = re.sub(r"[^a-zA-Z0-9_-]", "_", activity.get("activity_id", "chat"))
    st.download_button(
        "Chat herunterladen",
        data=chat_markdown(activity, state, participant_code=participant_code).encode("utf-8"),
        file_name=f"{filename}_chat.md", mime="text/markdown; charset=utf-8",
        key=key, on_click="ignore", disabled=disabled or not state.get("messages"),
    )
