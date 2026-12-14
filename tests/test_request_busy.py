"""Interrupted UI runs must reconnect to the same job and block other actions."""
from concurrent.futures import Future
from copy import deepcopy
from pathlib import Path
import tempfile
from threading import Event
import unittest
from unittest.mock import patch

import requests
import streamlit as st
from streamlit.testing.v1 import AppTest

from activity import enter_task
import reply_job
import session_store


class RequestBusyTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        database = patch.object(session_store, "DB_PATH", Path(temp.name) / "sessions.sqlite3")
        database.start()
        self.addCleanup(database.stop)
        self.activity = {
            "activity_id": "pia_cables_and_tester", "role": "PIA", "activity_name": "Test",
            "intro_sequence": "intro.md", "tasks": [{"task_title": "Welcome", "conversation": [
                {"message": "Bereit?"},
            ]}],
        }
        self.state = {"started": True, "task_index": 0, "messages": []}
        enter_task(self.state, self.activity["tasks"][0])
        self.store = session_store.SessionStore()
        self.token = self.store.create(self.activity, self.state)
        self.app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
        self.app.query_params["session"] = self.token
        self.app.run()

    def pause_pending(self, future):
        if not future.done():
            st.stop()  # Simulate interruption after the busy UI has rendered.
        return future.result()

    def test_reruns_and_second_submission_keep_original_job_and_message(self):
        future = Future()
        with patch("reply_job.start_reply", return_value=future) as start, patch(
            "request_ui.wait_for_reply", side_effect=self.pause_pending
        ):
            self.app.chat_input[0].set_value("Message A").run()
            self.assertFalse(self.app.exception)
            self.assertTrue(all(button.disabled for button in self.app.button))
            self.assertTrue(self.app.get("download_button")[0].proto.disabled)
            self.assertFalse(self.app.chat_input[0].disabled)
            self.assertTrue(any(message.value == "Message A" for message in self.app.text))
            original = self.app.session_state["pending_reply"]
            # Even a late frontend submission or Information callback is ignored.
            self.app.chat_input[0].set_value("Message B").run()
            self.app.button(key="open_intro").click().run()
            self.assertIs(self.app.session_state["pending_reply"], original)
            self.assertNotIn("sidebar_command", self.app.session_state)
            self.assertEqual(start.call_count, 1)
            self.assertEqual(self.store.load(self.token)[1]["messages"], self.state["messages"])
            updated = deepcopy(self.state)
            updated["messages"] += [original["message"], {"role": "assistant", "content": "Answer A"}]
            future.set_result((updated, None))
            self.app.run()
            self.app.run()
            self.assertFalse(self.app.exception)
            self.assertNotIn("pending_reply", self.app.session_state)
            self.assertFalse(self.app.button(key="open_intro").disabled)
            self.assertEqual(start.call_count, 1)
            self.assertEqual([m["content"] for m in self.store.load(self.token)[1]["messages"]][-2:],
                             ["Message A", "Answer A"])

    def test_request_failure_unlocks_controls_and_allows_retry(self):
        failed = Future()
        failed.set_exception(requests.Timeout())
        with patch("reply_job.start_reply", return_value=failed):
            self.app.chat_input[0].set_value("Message A").run()
            self.assertTrue(self.app.error)
            self.app.run()
        self.assertFalse(self.app.exception)
        self.assertNotIn("pending_reply", self.app.session_state)
        self.assertFalse(self.app.button(key="open_intro").disabled)
        self.assertEqual(self.store.load(self.token)[1]["messages"], self.state["messages"])
        with patch("guardrail.guarded_reply", return_value="Answer"), patch(
            "completion.step_complete", return_value=False
        ):
            self.app.chat_input[0].set_value("Try again").run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.store.load(self.token)[1]["messages"][-1]["content"], "Answer")

    def test_worker_uses_a_snapshot_without_blocking_the_ui_thread(self):
        entered, release = Event(), Event()

        def delayed(*args, **kwargs):
            entered.set()
            if not release.wait(5):
                raise TimeoutError("Test worker was not released")
            return "Answer"

        with patch("guardrail.guarded_reply", side_effect=delayed), patch(
            "completion.step_complete", return_value=False
        ):
            state = deepcopy(self.state)
            future = reply_job.start_reply(self.activity, self.activity["tasks"][0], state,
                                           {"role": "user", "content": "Message A"})
            try:
                self.assertTrue(entered.wait(2))
                self.assertFalse(future.done())
                state["messages"].append({"role": "user", "content": "Unrelated"})
            finally:
                release.set()
            updated, error = future.result(timeout=5)
        self.assertIsNone(error)
        self.assertNotIn("Unrelated", [m["content"] for m in updated["messages"]])


if __name__ == "__main__":
    unittest.main()
