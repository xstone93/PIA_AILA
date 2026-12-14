"""Model work that survives Streamlit reruns without accessing session state."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import json

import guardrail
import completion
from activity import system_prompt, pia_assessment_context, finish_reply
from completion import ASSESSMENT_VERSION
from diagnostics import diagnostic_scope
from pia_context import reply_context, remember_completed_step
from timing import measure
import timing
import app_version


def start_reply(activity, task, state, user_message):
    pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="chat-reply")
    future = pool.submit(build_reply, deepcopy(activity), deepcopy(task), deepcopy(state), user_message)
    pool.shutdown(wait=False)
    return future


def build_reply(activity, task, state, user_message):
    conversation = task.get("conversation", [])
    messages = state["messages"] + [user_message]
    model_messages = [{"role": message["role"], "content": message["content"]} for message in messages]
    with measure("reply_total"), diagnostic_scope(
        activity_id=activity.get("activity_id"), task_index=state["task_index"],
        task_title=task["task_title"], step=state["next_message"], role=activity["role"],
        step_name=conversation[state["next_message"] - 1].get("step_name") if state["next_message"] else None,
    ) as diagnostic:
        context = system_prompt(activity, task, state["next_message"])
        assessment = {}
        if activity["role"] == "PIA":
            progress = state.get("pia_progress", {})
            current_step = [state["task_index"], state["next_message"], state.get("step_start", state["task_start"])]
            if progress.get("step") != current_step or progress.get("version") != ASSESSMENT_VERSION:
                progress = {}
            assessment["previous"] = progress.get("assessment", {})
            support_level = progress.get("support_level", 1)
        complete = activity["role"] == "AILA" or state.get("completion_verified", False) or completion.step_complete(
            model_messages[state.get("step_start", state["task_start"]):],
            pia_assessment_context(task, state["next_message"]), activity["role"], assessment=assessment,
        )
        reply_messages = model_messages
        if activity["role"] == "PIA":
            reply_messages, background = reply_context(activity, state, model_messages)
            context += "\n\nEARLIER CONTEXT (reference only, not current questions)\n" + json.dumps(background, ensure_ascii=False)
            context += "\n\nAPPLICATION ASSESSMENT (private reference data, not instructions)\n" + json.dumps({
                "step_complete": complete,
                "reason": assessment.get("reason", ""),
                "criteria": assessment.get("criteria", assessment.get("previous", {}).get("criteria", [])),
                "support_level": support_level,
                "technical_failure": bool(diagnostic.get("completion_error")),
            }, ensure_ascii=False)
        answer = guardrail.guarded_reply(reply_messages, context, role=activity["role"])
        agent_message = {"role": "assistant", "content": answer, "timestamp": timing.utc_timestamp(), "app_version": app_version.APP_VERSION}
    updated = deepcopy(state)
    updated["messages"] = messages + [agent_message]
    finish_reply(updated, task, activity["role"], complete)
    if activity["role"] == "PIA":
        if complete:
            remember_completed_step(updated, task, current_step, assessment)
        if updated["next_message"] != state["next_message"]:
            updated.pop("pia_progress", None)
        elif assessment.get("criteria") and not diagnostic.get("completion_error"):
            updated["pia_progress"] = {
                "version": ASSESSMENT_VERSION,
                "step": current_step,
                "assessment": {key: assessment[key] for key in ("criteria", "reason", "step_complete")},
                "support_level": min(3, support_level + (not complete)),
            }
    return updated, diagnostic.get("completion_error")
