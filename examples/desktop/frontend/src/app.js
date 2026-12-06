// @ts-check
import { Greet, Work } from './bindings/example.com/wails-skill/desktop/internal/service/demoservice.js';
import { Events, CancelError } from '/wails/runtime.js';
import { DemoNative, DemoProgress } from './bindings/events/index.js';
import { createController } from './controller.js';

const input = /** @type {HTMLInputElement} */ (document.getElementById('name'));
const greetStatus = /** @type {HTMLElement} */ (document.getElementById('greet-status'));
const status = /** @type {HTMLElement} */ (document.getElementById('status'));
const start = /** @type {HTMLButtonElement} */ (document.getElementById('work'));
const cancel = /** @type {HTMLButtonElement} */ (document.getElementById('cancel'));
const nativeStatus = /** @type {HTMLElement} */ (document.getElementById('native-status'));
const controller = createController({
    greet: Greet, work: Work,
    isCancellation: error => error instanceof CancelError,
    id: () => Array.from(crypto.getRandomValues(new Uint32Array(4)), n => n.toString(16).padStart(8, '0')).join(''),
    greetStatus: text => { greetStatus.textContent = text; },
    workStatus: text => { status.textContent = text; },
    busy: value => { start.disabled = value; cancel.disabled = !value; },
});
const unsubscribe = Events.On(DemoProgress, (event) => controller.progress(event.data));
const unsubscribeNative = Events.On(DemoNative, (event) => {
    if (typeof event.data === 'string') nativeStatus.textContent = event.data;
});
document.getElementById('greet')?.addEventListener('click', () => { void controller.greet(input.value); });
start.addEventListener('click', () => { void controller.work(); });
cancel.addEventListener('click', controller.cancel);
window.addEventListener('pagehide', () => {
    try { controller.dispose(); } finally { unsubscribe(); unsubscribeNative(); }
}, {once: true});
// A restored document needs new subscriptions and fresh window-owned state.
window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
