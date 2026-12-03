"""Read-only research views and lossless exports of persisted sessions."""
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sqlite3
import zipfile

from chat_export import chat_markdown

DATA_DIR = Path(__file__).resolve().parent / "data"
SOURCES = {"Studie": "sessions.sqlite3", "Preview": "preview_sessions.sqlite3"}


def load_sessions(data_dir=DATA_DIR):
    records, warnings = [], []
    for source, filename in SOURCES.items():
        path = Path(data_dir) / filename
        if not path.is_file():
            warnings.append(f"{filename}: Datei nicht vorhanden.")
            continue
        try:
            connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
            try:
                rows = connection.execute("SELECT * FROM sessions ORDER BY updated_at DESC, id").fetchall()
            finally:
                connection.close()
            for row in rows:
                record = dict(row)
                record["source"] = source
                try:
                    record["activity"] = json.loads(record["activity"])
                    record["state"] = json.loads(record["state"])
                    if not isinstance(record["activity"], dict) or not isinstance(record["state"], dict):
                        raise ValueError("Snapshot ist kein Objekt")
                    records.append(record)
                except (ValueError, TypeError) as error:
                    warnings.append(f"{filename}, Sitzung {row['id']}: ungültige Daten ({error}).")
        except sqlite3.Error as error:
            warnings.append(f"{filename}: {error}")
    return records, warnings


def activities(record):
    snapshot, state = record["activity"], record["state"]
    if snapshot.get("kind") == "study":
        for key, progress in state.get("activities", {}).items():
            yield key, snapshot.get("activities", {}).get(key, {}), progress
    else:
        yield snapshot.get("activity_id", "activity"), snapshot, state


def message_rows(record):
    for activity_id, definition, progress in activities(record):
        markers = {m["message_index"]: m.get("task_title", "") for m in progress.get("task_markers", [])}
        task = "Nicht dokumentiert"
        for index, message in enumerate(progress.get("messages", [])):
            task = markers.get(index, task)
            yield {"source": record["source"], "session_id": record["id"],
                   "participant_code": record["state"].get("participant_code") or record.get("participant_code"),
                   "group": record["state"].get("group") or record.get("study_group"),
                   "activity_id": activity_id, "agent": definition.get("role", "Unbekannt"),
                   "task": task, "message_index": index, "role": message.get("role"),
                   "timestamp_utc": message.get("timestamp", ""), "type": message.get("type", "text"),
                   "content": message.get("content", ""), "app_version": message.get("app_version", ""),
                   "message_json": json.dumps(message, ensure_ascii=False)}


def summary(record):
    state = record["state"]
    messages = list(message_rows(record))
    return {"source": record["source"], "session_id": record["id"],
            "participant_code": state.get("participant_code") or record.get("participant_code") or "",
            "group": state.get("group") or record.get("study_group") or "",
            "status": state.get("phase") or ("completed" if state.get("completed") else "started" if state.get("started") else "not_started"),
            "created_at_utc": record.get("created_at", ""), "updated_at_utc": record.get("updated_at", ""),
            "study_version": state.get("study_version") or record.get("study_version") or "",
            "app_version": record["activity"].get("app_version", ""),
            "activities": ", ".join(key for key, _, _ in activities(record)),
            "messages": len(messages), "user_messages": sum(m["role"] == "user" for m in messages),
            "revision": record.get("revision", 0)}


def csv_bytes(rows):
    if not rows:
        return b"\xef\xbb\xbf"
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        # Prevent spreadsheet applications from interpreting participant input as formulas.
        writer.writerow({key: "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else value for key, value in row.items()})
    return output.getvalue().encode("utf-8-sig")


def export_archive(records):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("sessions.csv", csv_bytes([summary(r) for r in records]))
        archive.writestr("messages.csv", csv_bytes([m for r in records for m in message_rows(r)]))
        archive.writestr("sessions.json", json.dumps({"export_schema_version": 1,
            "exported_at_utc": datetime.now(timezone.utc).isoformat(), "sessions": records}, ensure_ascii=False, indent=2))
        for number, record in enumerate(records, 1):
            lines = ["# Sitzung", "", "```json", json.dumps(summary(record), ensure_ascii=False, indent=2), "```", ""]
            for _, definition, progress in activities(record):
                lines.append(chat_markdown(definition, progress, participant_code=summary(record)["participant_code"]))
            archive.writestr(f"transcripts/{number:04d}_{record['source']}.md", "\n".join(lines))
        archive.writestr("README.txt", """PIA / AILA Forschungsdatenexport
sessions.csv: eine Zeile je Sitzung; messages.csv: eine Zeile je Nachricht.
Verknüpfung immer über source + session_id, Aktivitäten zusätzlich über activity_id.
message_index beginnt bei 0 pro Aktivität; Reihenfolge bleibt auch ohne Zeitstempel erhalten.
Zeitangaben in CSV/JSON sind UTC; SQLite-Zeitstempel ohne Offset sind ebenfalls UTC.
Transkripte zeigen Nachrichtenzeiten in Europe/Vienna. Fehlende Zeiten werden nicht ergänzt.
sessions.json enthält vollständige gespeicherte Zustände und Inhalts-Snapshots einschließlich
Aufgaben, Rollen, Studienkonfiguration, Checkpoints und Bewertungsmetadaten.
CSV ist UTF-8 mit BOM. Potenzielle Tabellenformeln werden mit Apostroph entschärft;
Originaltexte und sämtliche Nachrichtenfelder bleiben im JSON unverändert erhalten.
Bilder sind im Transkript Textverweise; externe Markdown-/Bilddateien sind nicht eingebettet.
Fragebogen-Checkpoints dokumentieren nur selbst bestätigte Abschlüsse, keine Survey-Antworten.
Erstellungs- bis Änderungszeit ist keine aktive Bearbeitungsdauer. Keine Online-Präsenzmessung.
Der Export enthält Teilnahmecodes, Gesprächsinhalte und geheime Session-IDs (Zugangsschlüssel).
Nur im geschützten Studienkontext speichern und weitergeben.
""")
    return output.getvalue()

