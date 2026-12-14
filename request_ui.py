"""Keep the next chat message editable while preventing rerun-producing actions."""
import streamlit as st
from uuid import uuid4
from time import sleep


def wait_for_reply(future):
    heartbeat = st.empty()
    while not future.done():
        heartbeat.caption("Du kannst bereits deine nächste Nachricht schreiben.")
        sleep(0.1)
    return future.result()


def request_ui(busy):
    # Native chat_input has no separate submit lock. Keep the widget enabled and
    # intercept send gestures before React sees them. Install once per browser;
    # update the busy value on every run. Restore unsent text only on remount.
    st.html("""
    <script>
    // request-lock-SCRIPT_ID
    (() => {
        if (!window.activityRequestLock) {
            const lock = window.activityRequestLock = {
                busy: false, buttons: new Map(), draft: '', textarea: null,
                scope: window.location.search
            };
            const textareaSelector = '[data-testid="stChatInputTextArea"]';
            const apply = () => {
                const textarea = document.querySelector(textareaSelector);
                // A completed step can temporarily remove chat_input. Restore B
                // when the next step mounts it, without submitting anything.
                if (textarea && textarea !== lock.textarea) {
                    lock.textarea = textarea;
                    if (lock.draft && !textarea.value) {
                        Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')
                            .set.call(textarea, lock.draft);
                        textarea.dispatchEvent(new Event('input', {bubbles: true}));
                    }
                }
                if (lock.busy) {
                    document.querySelectorAll('button').forEach(button => {
                        if (!lock.buttons.has(button)) lock.buttons.set(button, button.disabled);
                        if (!button.disabled) button.disabled = true;
                    });
                } else {
                    lock.buttons.forEach((disabled, button) => {
                        if (button.matches('[data-testid="stChatInputSubmitButton"]')) {
                            button.disabled = !document.querySelector('[data-testid="stChatInputTextArea"]')?.value.trim();
                        } else button.disabled = disabled;
                    });
                    lock.buttons.clear();
                }
            };
            lock.setBusy = busy => { lock.busy = busy; apply(); };
            const block = event => { event.preventDefault(); event.stopImmediatePropagation(); };
            const isChat = target => target.closest('[data-testid="stChatInput"]');
            document.addEventListener('input', event => {
                if (event.target.matches(textareaSelector)) lock.draft = event.target.value;
            }, true);
            const submitted = () => {
                lock.draft = '';
                lock.setBusy(true);
            };
            document.addEventListener('keydown', event => {
                if (!isChat(event.target) || event.key !== 'Enter' || event.shiftKey || event.ctrlKey || event.metaKey || event.isComposing) return;
                if (lock.busy) block(event);
                else if (event.target.value?.trim()) queueMicrotask(submitted);
            }, true);
            document.addEventListener('click', event => {
                const button = event.target.closest('button');
                if (!button) return;
                if (lock.busy) block(event);
                else if (isChat(button) && !button.disabled &&
                    document.querySelector('[data-testid="stChatInputTextArea"]')?.value.trim()) {
                    queueMicrotask(submitted);
                }
            }, true);
            new MutationObserver(apply).observe(document.body, {
                subtree: true, childList: true, attributes: true, attributeFilter: ['disabled']
            });
        }
        const lock = window.activityRequestLock;
        if (lock.scope !== window.location.search) {
            lock.scope = window.location.search;
            lock.draft = '';
        }
        window.activityRequestLock.setBusy(BUSY);
    })();
    </script>
    """.replace("BUSY", "true" if busy else "false").replace("SCRIPT_ID", uuid4().hex),
            unsafe_allow_javascript=True)
