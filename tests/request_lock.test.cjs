// Run with: node --test tests/request_lock.test.cjs
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');

const script = readFileSync(join(__dirname, '../request_ui.py'), 'utf8')
    .match(/<script>([\s\S]*?)<\/script>/)[1];

function fixture() {
    const listeners = new Map();
    class Textarea {
        constructor() {this._value = ''; this.disabled = false;}
        get value() {return this._value;}
        set value(value) {this._value = value;}
        closest() {return true;}
        matches() {return true;}
        dispatchEvent(event) {listeners.get(event.type)({...event, target: this});}
    }
    let textarea = new Textarea();
    function button(chat, disabled = false) {
        return {disabled, closest(selector) {return selector === 'button' ? this : chat;},
            matches: () => chat};
    }
    const send = button(true, true), info = button(false), unavailable = button(false, true);
    const buttons = [send, info, unavailable];
    let mutation;
    const context = vm.createContext({window: {location: {search: '?session=test'}}, queueMicrotask,
        HTMLTextAreaElement: Textarea, Event: class {constructor(type) {this.type = type;}},
        document: {body: {}, querySelectorAll: () => buttons, querySelector: () => textarea,
            addEventListener: (type, handler) => listeners.set(type, handler)},
        MutationObserver: class {constructor(callback) {mutation = callback;} observe() {}},
    });
    const render = busy => vm.runInContext(script.replace('BUSY', String(busy)), context);
    function dispatch(type, target, extra = {}) {
        const event = {target, key: 'Enter', prevented: false,
            preventDefault() {this.prevented = true;}, stopImmediatePropagation() {}, ...extra};
        listeners.get(type)(event);
        return event;
    }
    render(false);
    return {get textarea() {return textarea;}, send, info, unavailable, buttons, render, dispatch,
        remount() {textarea = new Textarea(); mutation();},
        lock: context.window.activityRequestLock, mutate: () => mutation()};
}

test('message A submits, B remains editable but Enter and buttons are blocked until unlock', async () => {
    const f = fixture();
    f.textarea.value = 'Message A';
    f.send.disabled = false;
    assert.equal(f.dispatch('keydown', f.textarea).prevented, false);
    await Promise.resolve();
    assert.equal(f.lock.busy, true);
    assert.ok(f.buttons.every(button => button.disabled));
    // React clears A; the user can type B without sending it.
    f.textarea.value = 'Message B';
    f.dispatch('input', f.textarea);
    assert.equal(f.textarea.disabled, false);
    assert.equal(f.dispatch('keydown', f.textarea).prevented, true);
    assert.equal(f.dispatch('click', f.info).prevented, true);
    f.send.disabled = false; // A React update must not reopen submission.
    f.mutate();
    assert.equal(f.send.disabled, true);
    f.render(true);
    f.render(false);
    assert.equal(f.textarea.value, 'Message B');
    assert.equal(f.info.disabled, false);
    assert.equal(f.send.disabled, false);
    assert.equal(f.unavailable.disabled, true);
    assert.equal(f.lock.busy, false);
    f.remount();
    assert.equal(f.textarea.value, 'Message B');
    assert.equal(f.lock.busy, false);
});

test('click submission locks immediately, empty input and modified Enter do not lock', async () => {
    const f = fixture();
    for (const extra of [{}, {shiftKey: true}, {ctrlKey: true}, {metaKey: true}, {isComposing: true}]) {
        f.dispatch('keydown', f.textarea, extra);
        await Promise.resolve();
        assert.equal(f.lock.busy, false);
    }
    f.textarea.value = 'Message A';
    for (const extra of [{shiftKey: true}, {ctrlKey: true}, {metaKey: true}, {isComposing: true}]) {
        f.dispatch('keydown', f.textarea, extra);
        await Promise.resolve();
        assert.equal(f.lock.busy, false);
    }
    f.send.disabled = false;
    f.dispatch('click', f.send);
    await Promise.resolve();
    assert.equal(f.lock.busy, true);
    f.textarea.value = '';
    f.render(false);
    assert.equal(f.send.disabled, true);
    assert.equal(f.lock.busy, false);
});
