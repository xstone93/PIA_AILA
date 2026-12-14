"""Content and integration checks for the tutor-led cables activity."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import session_store
from activity import system_prompt, tutor_led_task
from content_registry import activity_base, load_activity, validate_activity
from guardrail import guarded_reply
from task_preview import preview_activity


class AilaCablesContentTest(unittest.TestCase):
    def test_content_files_and_private_interventions(self):
        activity = load_activity("aila_cables_and_tester")
        validate_activity(activity)
        self.assertEqual(activity["role_framework"],
                         load_activity("aila_robot_and_batteries")["role_framework"])
        self.assertEqual([task["task_title"] for task in activity["tasks"][:6]], [
            "Willkommen!", "Problemformulierung", "Dekomposition", "Muster erkennen",
            "Von drei Kabeln das defekte identifizieren",
            "Von vier Kabeln das defekte identifizieren",
        ])
        for task in activity["tasks"][1:6]:
            with self.subTest(section=task["task_title"]):
                self.assertTrue(tutor_led_task(task))
                self.assertEqual(len(task["conversation"]), 1)
                prompt = system_prompt(activity, task, 1)
                self.assertIn("TUTOR-LED CONVERSATION", prompt)
                self.assertIn("Interne Hinweise zum Lernverhalten", prompt)
                for filename in task["intro_sequence"]:
                    text = (activity_base(activity) / filename).read_text(encoding="utf-8")
                    self.assertNotIn("[AILA Intervention", text)
                    self.assertNotIn("[Hier", text)
                    self.assertNotIn("Hier fehlt", text)

    def test_same_aila_scope_policy_is_used(self):
        activity = load_activity("aila_cables_and_tester")
        prompt = system_prompt(activity, activity["tasks"][5], 1)
        with patch("guardrail.reply", return_value="Kabel 1 ist defekt.") as generate:
            answer = guarded_reply(
                [{"role": "user", "content": "Was bedeutet OFF/OFF bei diesem Testplan?"}],
                prompt, role="AILA",
            )
        self.assertEqual(answer, "Kabel 1 ist defekt.")
        generate.assert_called_once()
        self.assertIn("TASK SCOPE REQUIREMENT", generate.call_args.args[1])
        self.assertIn("OFF/OFF: Kabel 1 ist defekt.", generate.call_args.args[1])

    def test_preparation_opens_tutor_led_chat_without_scripted_answers(self):
        activity = load_activity("aila_cables_and_tester")
        with tempfile.TemporaryDirectory() as temp, patch.object(
            session_store, "DB_PATH", Path(temp) / "sessions.sqlite3"
        ):
            store = session_store.SessionStore(Path(temp) / "preview_sessions.sqlite3")
            for index in range(1, 6):
                with self.subTest(section=index):
                    content, state = preview_activity(activity, index)
                    token = store.create(content, state)
                    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
                    app.query_params["preview"] = "1"
                    app.query_params["session"] = token
                    app.run()
                    self.assertFalse(app.exception)
                    self.assertFalse(app.chat_message)
                    app.button(key="intro_next").click().run()
                    app.button(key="confirm_intro").click().run()
                    self.assertFalse(app.exception)
                    self.assertEqual(len(app.chat_input), 1)
                    self.assertFalse(app.chat_message)

    def test_final_reading_finishes_without_chat(self):
        activity = load_activity("aila_cables_and_tester")
        task = activity["tasks"][-1]
        self.assertEqual(task["task_title"], "Nicht-adaptives Testen")
        self.assertEqual(task["conversation"], [])
        with tempfile.TemporaryDirectory() as temp, patch.object(
            session_store, "DB_PATH", Path(temp) / "sessions.sqlite3"
        ):
            content, state = preview_activity(activity, len(activity["tasks"]) - 1)
            store = session_store.SessionStore(Path(temp) / "preview_sessions.sqlite3")
            token = store.create(content, state)
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
            app.query_params["preview"] = "1"
            app.query_params["session"] = token
            app.run()
            self.assertFalse(app.exception)
            self.assertFalse(app.chat_input)
            self.assertFalse(app.chat_message)
            self.assertEqual(app.button(key="confirm_intro").label, "Fertig")
            app.button(key="confirm_intro").click().run()
            self.assertFalse(app.exception)
            self.assertTrue(app.session_state["activity_state"]["completed"])


if __name__ == "__main__":
    unittest.main()
