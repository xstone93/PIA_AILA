"""Separate local researcher dashboard: streamlit run session_dashboard.py."""
from collections import Counter
import streamlit as st

from session_analysis import activities, export_archive, load_sessions, message_rows, summary

st.set_page_config(page_title="PIA / AILA · Sessions", layout="wide")
st.title("PIA / AILA · Session-Auswertung")
st.caption("Forschungsansicht · Datenbanken werden ausschließlich gelesen · Zeitangaben in UTC")
st.info("Diese Ansicht enthält Teilnahmecodes und Gesprächsinhalte. Separat und zugriffsgeschützt betreiben. Alle gespeicherten Sessions sind sichtbar; Online-Präsenz wird nicht erfasst.")
st.button("Daten aktualisieren")
records, warnings = load_sessions()
for warning in warnings:
    st.warning(warning)
if not records:
    st.info("Keine lesbaren Sessions vorhanden.")
    st.stop()

with st.sidebar:
    st.header("Filter")
    sources = st.multiselect("Datenquelle", ["Studie", "Preview"], default=["Studie", "Preview"])
    statuses = sorted({summary(r)["status"] for r in records})
    statuses = st.multiselect("Status / Studienphase", statuses, default=statuses)
    groups = st.multiselect("Studiengruppe", ["A", "B", "Ohne Gruppe"], default=["A", "B", "Ohne Gruppe"])
    query = st.text_input("Teilnahmecode oder Session-ID suchen").strip().casefold()
filtered = []
for record in records:
    row = summary(record)
    if row["source"] in sources and row["status"] in statuses and (row["group"] or "Ohne Gruppe") in groups and (not query or query in row["participant_code"].casefold() or query in row["session_id"].casefold()):
        filtered.append(record)
if not filtered:
    st.info("Keine Sessions entsprechen den Filtern.")
    st.stop()
rows = [summary(r) for r in filtered]
columns = st.columns(4)
for column, label, value in zip(columns, ["Sessions", "Studie", "Preview", "Nachrichten"], [len(rows), sum(r["source"] == "Studie" for r in rows), sum(r["source"] == "Preview" for r in rows), sum(r["messages"] for r in rows)]):
    column.metric(label, value)
left, right = st.columns(2)
with left:
    st.subheader("Studienphase / Status")
    st.bar_chart([{"Status": key, "Sessions": value} for key, value in Counter(r["status"] for r in rows).items()], x="Status", y="Sessions")
with right:
    st.subheader("Nachrichten nach Agent und Quelle")
    counts = Counter(f"{m['agent']} · {r['source']}" for r in filtered for m in message_rows(r))
    if counts:
        st.bar_chart([{"Agent / Quelle": key, "Nachrichten": value} for key, value in counts.items()], x="Agent / Quelle", y="Nachrichten")
st.subheader("Neu angelegte Sessions pro Tag (UTC)")
st.bar_chart([{"Tag (UTC)": key, "Sessions": value} for key, value in sorted(Counter(r["created_at_utc"][:10] for r in rows).items())], x="Tag (UTC)", y="Sessions")
st.subheader("Session-Übersicht")
st.dataframe(rows, hide_index=True, width="stretch")
st.caption("Exports beziehen sich auf die aktuelle Filterung. JSON enthält zusätzlich die vollständigen gespeicherten Inhalts- und Zustandsdaten.")
if st.button("Export der gefilterten Sessions vorbereiten"):
    st.download_button("ZIP herunterladen", export_archive(filtered), "sessions_export.zip", "application/zip", on_click="ignore")

st.subheader("Einzelne Session ansehen")
selected = st.selectbox("Session", range(len(filtered)), format_func=lambda i: f"{rows[i]['source']} · {rows[i]['participant_code'] or 'Ohne Teilnahmecode'} · {rows[i]['created_at_utc']} · {rows[i]['session_id'][:10]}…")
record = filtered[selected]
st.json(summary(record))
if st.button("Export dieser Session vorbereiten"):
    st.download_button("Session-ZIP herunterladen", export_archive([record]), "session_export.zip", "application/zip", on_click="ignore")
transcript, metadata = st.tabs(["Gesprächsverläufe", "Vollständige gespeicherte Daten"])
with transcript:
    for activity_id, definition, progress in activities(record):
        st.markdown(f"### {definition.get('activity_name', activity_id)} · {definition.get('role', '')}")
        tasks = definition.get("tasks", [])
        completed = progress.get("completed", False)
        st.caption(f"Status: {'abgeschlossen' if completed else 'offen'} · Abschnitt: {progress.get('task_index', 0) + 1} / {len(tasks) or '?'}")
        messages = [m for m in message_rows(record) if m["activity_id"] == activity_id]
        if not messages:
            st.caption("Noch keine Nachrichten gespeichert.")
        last_task = None
        for message in messages:
            if message["task"] != last_task:
                st.markdown(f"**{message['task']}**")
                last_task = message["task"]
            with st.chat_message("user" if message["role"] == "user" else "assistant"):
                st.caption(f"{message['role']} · {message['timestamp_utc'] or 'Zeitstempel nicht verfügbar'} · Version: {message['app_version'] or 'nicht dokumentiert'}")
                st.text(message["content"])
with metadata:
    st.json(record)
