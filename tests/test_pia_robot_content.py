"""Integration checks for the PIA robot-and-batteries teaching sequence."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import session_store
from activity import finish_reply, pia_assessment_context, system_prompt
from content_registry import load_activity, validate_activity
from guardrail import guarded_reply
from task_preview import preview_activity


class PiaRobotContentTest(unittest.TestCase):
    def setUp(self):
        self.activity = load_activity("pia_robot_and_batteries")

    def test_complete_source_sequence_and_valid_assets(self):
        validate_activity(self.activity)
        self.assertEqual(self.activity["role_framework"],
                         load_activity("pia_cables_and_tester")["role_framework"])
        self.assertEqual([task["task_title"] for task in self.activity["tasks"]], [
            "Willkommen", "Einführung in das Szenario", "Problemformulierung",
            "Dekomposition", "Verbindungslinien zählen und die Gesamtdistanz berechnen",
            "Muster erkennen", "Eine Formel herleiten und überprüfen: Die Verbindungslinien-Formel",
            "Knoten und Verbindungslinien", "Eine Formel herleiten und überprüfen: Die Knoten-Formel",
            "Überprüfung der Verbindungslinien-Formel und der Knoten-Formel", "Ende der Aufgabe",
        ])

    def test_progression_and_current_question_guardrail(self):
        task = self.activity["tasks"][4]
        _, state = preview_activity(self.activity, 4)
        self.assertIn("Wie viele Verbindungslinien", state["messages"][-1]["content"])
        self.assertEqual(state["next_message"], 1)
        prompt = system_prompt(self.activity, task, state["next_message"])
        assessment = pia_assessment_context(task, state["next_message"])
        self.assertIn("Hinweis-Eskalationsprotokoll", prompt)
        self.assertIn("3 Verbindungslinien", assessment)
        self.assertNotIn("6 Gesamtdurchquerungen", assessment)
        with patch("guardrail.reply", side_effect=["Denke an die Linien zwischen den Knoten.",
                                                '{"allowed": true, "violations": []}']) as reply:
            guarded_reply([{"role": "user", "content": "Ich weiß es nicht."}], prompt, "PIA")
        self.assertEqual(reply.call_count, 2)
        self.assertIn("Hinweis-Eskalationsprotokoll", reply.call_args_list[0].args[1])
        finish_reply(state, task, "PIA", False)
        self.assertEqual(state["next_message"], 1)
        finish_reply(state, task, "PIA", True)
        self.assertIn("Wie oft", state["messages"][-1]["content"])
        self.assertEqual(state["next_message"], 2)

    def test_diagrams_and_questions_render_in_preview(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
            session_store, "DB_PATH", Path(temp) / "sessions.sqlite3"
        ):
            store = session_store.SessionStore(Path(temp) / "preview_sessions.sqlite3")
            for index in (1, 2, 4, 7, 9):
                with self.subTest(section=index):
                    content, state = preview_activity(self.activity, index)
                    token = store.create(content, state)
                    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
                    app.query_params["preview"] = "1"
                    app.query_params["session"] = token
                    app.run(timeout=15)
                    self.assertFalse(app.exception)
                    self.assertTrue(app.chat_message)


if __name__ == "__main__":
    unittest.main()
