import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import zipfile

from session_analysis import csv_bytes, export_archive, load_sessions, message_rows, summary
from session_store import SessionStore


class SessionAnalysisTest(unittest.TestCase):
    def test_read_only_sources_and_export_of_study_and_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            definition = {'activity_id': 'pia_test', 'role': 'PIA', 'activity_name': 'Übung', 'tasks': []}
            progress = {'messages': [{'role': 'user', 'content': '=Hallo; Grüße', 'extra': 'retained'}],
                        'task_markers': [{'message_index': 0, 'task_title': 'Erklären'}]}
            study = {'kind': 'study', 'activities': {'pia_test': definition}, 'config': {'version': 'v1'}}
            state = {'phase': 'activity', 'group': 'A', 'participant_code': 'P1', 'activities': {'pia_test': progress},
                     'checkpoints': {'pre_study': {'verification': 'self_reported'}}}
            SessionStore(root / 'sessions.sqlite3').create(study, state)
            SessionStore(root / 'preview_sessions.sqlite3').create(definition, progress)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            records, warnings = load_sessions(root)
            self.assertFalse(warnings)
            self.assertEqual(len(records), 2)
            self.assertEqual(summary(records[0])['participant_code'], 'P1')
            self.assertEqual(summary(records[1])['messages'], 1)
            message = list(message_rows(records[0]))[0]
            self.assertEqual(message['task'], 'Erklären')
            self.assertEqual(message['timestamp_utc'], '')
            with zipfile.ZipFile(io.BytesIO(export_archive(records))) as archive:
                data = json.loads(archive.read('sessions.json'))
                self.assertEqual(data['sessions'], records)
                self.assertIn("'=Hallo", archive.read('messages.csv').decode('utf-8-sig'))
                transcript = archive.read('transcripts/0001_Studie.md').decode()
                self.assertIn('Grüße', transcript)
                self.assertIn('Erklären', transcript)
                self.assertIn('P1', transcript)
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_missing_database_is_not_created(self):
        with tempfile.TemporaryDirectory() as directory:
            records, warnings = load_sessions(directory)
            self.assertEqual(records, [])
            self.assertEqual(len(warnings), 2)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_legacy_schema_and_corrupt_record(self):
        with tempfile.TemporaryDirectory() as directory:
            with sqlite3.connect(Path(directory) / 'sessions.sqlite3') as connection:
                connection.execute('CREATE TABLE sessions (id TEXT, activity TEXT, state TEXT, updated_at TEXT)')
                connection.execute("INSERT INTO sessions VALUES ('ok', '{}', '{}', '2026-01-01')")
                connection.execute("INSERT INTO sessions VALUES ('bad', 'broken', '{}', '2026-01-01')")
            connection.close()
            records, warnings = load_sessions(directory)
            self.assertEqual(len(records), 1)
            self.assertEqual(summary(records[0])['status'], 'not_started')
            self.assertEqual(len(warnings), 2)

    def test_csv_formula_protection(self):
        self.assertIn("'@SUM", csv_bytes([{'text': '@SUM(1)'}]).decode('utf-8-sig'))


if __name__ == '__main__':
    unittest.main()

class DashboardTest(unittest.TestCase):
    def test_dashboard_filters_and_prepares_export(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        record = {'id': 'example', 'source': 'Preview', 'created_at': '2026-11-28 10:00:00',
                  'updated_at': '2026-11-28 10:01:00', 'activity': {'role': 'PIA', 'activity_id': 'test'},
                  'state': {'messages': [{'role': 'user', 'content': 'Hallo'}]}}
        with patch('session_analysis.load_sessions', return_value=([record], [])):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'session_dashboard.py')).run(timeout=30)
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, '1')
            app.button[1].click().run()
            self.assertFalse(app.exception)
            app.sidebar.multiselect[0].set_value(['Studie']).run()
            self.assertFalse(app.exception)
            self.assertTrue(any('Keine Sessions' in item.value for item in app.info))


if __name__ == '__main__':
    unittest.main()

