// Real pinned upstream Call/CancellablePromise modules, with a controlled transport.
// This is a runtime contract test, not a WebView or Go IPC test.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { setImmediate as tick } from 'node:timers/promises';
import { ByID, RuntimeError } from '../runtime-check/integration/calls.js';
import { CancelError } from '../runtime-check/integration/cancellable.js';
import { setTransport, objectNames } from '../runtime-check/integration/runtime.js';
import { createController } from '../src/controller.js';

function harness({ rejectOnCancel = false } = {}) {
    const jobs = new Map(), cancellation = [], output = {text:'', busy:false};
    let next = 0;
    setTransport({call: async (object, method, window, args) => {
        const callID = args['call-id'];
        if (object === objectNames.Call) {
            const job = Promise.withResolvers();
            jobs.set(callID, job);
            return job.promise;
        }
        assert.equal(object, objectNames.CancelCall);
        cancellation.push(callID);
        const job = jobs.get(callID);
        assert.ok(job);
        // Force the original response to arrive after the cancellation request.
        setImmediate(() => rejectOnCancel
            ? job.reject(new RuntimeError('context canceled'))
            : job.resolve(0));
    }});
    const controller = createController({
        greet: async name => name,
        work: (id, steps) => ByID(1, id, steps),
        id: () => `job-${++next}`,
        isCancellation: error => error instanceof CancelError,
        greetStatus: () => {},
        workStatus: text => {output.text = text;},
        busy: value => {output.busy = value;},
    });
    return {controller, jobs, cancellation, output};
}

async function drain() {
    await tick(); await tick();
    setTransport(null);
}

// A child process intentionally reproduces the old unhandled rejection. Do not
// install global rejection handlers, or the positive test would lose its value.
if (process.argv.includes('--reproduce-old-contract')) {
    const h = harness({rejectOnCancel:true});
    const work = h.controller.work(); h.controller.cancel();
    h.controller.progress({jobId:'job-1',completed:1,total:50});
    await work; await drain();
} else {
    test('old Go cancellation error reproduces CancelledRejectionError', () => {
        const result = spawnSync(process.execPath, ['--unhandled-rejections=strict', fileURLToPath(import.meta.url), '--reproduce-old-contract'], {encoding:'utf8', timeout:10000, windowsHide:true});
        assert.ifError(result.error);
        assert.notEqual(result.status, 0);
        assert.match(result.stderr, /CancelledRejectionError/);
        assert.match(result.stderr, /context canceled/);
    });
    test('real runtime early cancellation, repeated cancel and late successful response', async () => {
        const h = harness();
        const work = h.controller.work(); h.controller.cancel(); h.controller.cancel();
        assert.equal(h.cancellation.length, 0);
        h.controller.progress({jobId:'job-1',completed:1,total:50});
        await work; await drain();
        assert.equal(h.output.text, 'Cancelled');
        assert.equal(h.output.busy, false);
        assert.equal(h.cancellation.length, 1);
    });
    test('real runtime cancellation during progress followed by a new job', async () => {
        const h = harness();
        const work = h.controller.work();
        h.controller.progress({jobId:'job-1',completed:2,total:50});
        assert.equal(h.output.text, '2 / 50');
        h.controller.cancel(); await work;
        const next = h.controller.work();
        h.controller.progress({jobId:'job-1',completed:3,total:50});
        assert.equal(h.output.text, 'Cancelled');
        [...h.jobs.values()].at(-1).resolve(50);
        await next; await drain();
        assert.equal(h.output.text, 'Finished: 50');
    });
    test('real runtime disposal requests cancellation once and ignores late replies', async () => {
        const h = harness();
        const work = h.controller.work(); h.controller.dispose(); h.controller.dispose();
        await work; await drain();
        assert.equal(h.cancellation.length, 1);
        assert.equal(h.output.text, '');
    });
    test('real runtime genuine rejection remains visible', async () => {
        const h = harness();
        const work = h.controller.work();
        [...h.jobs.values()][0].reject(new RuntimeError('real failure'));
        await work; await drain();
        assert.equal(h.output.text, 'Operation failed: real failure');
    });
    test('real runtime completed call is not cancelled retroactively', async () => {
        const h = harness();
        const work = h.controller.work();
        [...h.jobs.values()][0].resolve(50);
        await work; h.controller.cancel(); await drain();
        assert.equal(h.output.text, 'Finished: 50');
        assert.equal(h.cancellation.length, 0);
    });
    test('real runtime completion and cancellation in same turn do not leak rejection', async () => {
        const h = harness();
        const work = h.controller.work();
        h.controller.progress({jobId:'job-1',completed:49,total:50});
        [...h.jobs.values()][0].resolve(50);
        h.controller.cancel(); await work; await drain();
        assert.ok(['Cancelled', 'Finished: 50'].includes(h.output.text));
        assert.equal(h.output.busy, false);
    });
}
