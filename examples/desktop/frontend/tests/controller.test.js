import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createController} from '../src/controller.js';

class TestCancelError extends Error {}
function deferred() {
    let resolve, reject, cancellations = 0;
    const promise = new Promise((ok, fail) => {resolve = ok; reject = fail;});
    promise.cancel = () => {cancellations++; reject(new TestCancelError('Cancelled'));};
    return {promise, resolve, reject, cancellations: () => cancellations};
}
function harness() {
    const greetings = [], jobs = [], output = {greet: '', work: '', busy: false};
    const controller = createController({
        greet: () => {const d = deferred(); greetings.push(d); return d.promise;},
        work: () => {const d = deferred(); jobs.push(d); return d.promise;},
        id: () => 'job', isCancellation: error => error instanceof TestCancelError, greetStatus: t => {output.greet = t;},
        workStatus: t => {output.work = t;}, busy: b => {output.busy = b;},
    });
    return {controller, greetings, jobs, output};
}
test('late greeting cannot overwrite work', async () => {
    const {controller, greetings, jobs, output} = harness();
    const g = controller.greet('Ada'), w = controller.work();
    jobs[0].resolve(50); await w; greetings[0].resolve('Hello'); await g;
    assert.equal(output.work, 'Finished: 50'); assert.equal(output.greet, 'Hello');
});
test('only newest greeting wins', async () => {
    const {controller, greetings, output} = harness();
    const first = controller.greet('first'), second = controller.greet('second');
    greetings[1].resolve('second'); await second; greetings[0].resolve('first'); await first;
    assert.equal(output.greet, 'second');
});
test('duplicate work and foreign progress ignored', async () => {
    const {controller, jobs, output} = harness();
    const work = controller.work(); await controller.work(); assert.equal(jobs.length, 1);
    controller.progress({jobId:'foreign',completed:1,total:50}); assert.equal(output.work,'');
    controller.progress({jobId:'job',completed:1,total:50}); assert.equal(output.work,'1 / 50');
    jobs[0].resolve(50); await work; assert.equal(output.busy,false);
});
test('dispose cancels once and ignores late replies', async () => {
    const {controller, jobs, greetings, output} = harness();
    const g = controller.greet('Ada'), w = controller.work();
    controller.dispose(); controller.dispose(); assert.equal(jobs[0].cancellations(),1);
    greetings[0].resolve('late'); await Promise.all([g,w]);
    assert.equal(output.greet,''); assert.equal(output.work,'');
    await controller.work(); assert.equal(jobs.length,1);
});
test('explicit cancellation releases busy state', async () => {
    const {controller, jobs, output} = harness();
    const w = controller.work(); controller.cancel();
    assert.equal(jobs[0].cancellations(),0);
    controller.progress({jobId:'job',completed:1,total:50}); await w;
    assert.equal(jobs[0].cancellations(),1); assert.equal(output.busy,false);
    assert.match(output.work,/Cancelled/);
});

test('partial count is cancellation, not successful completion', async () => {
    const {controller, jobs, output} = harness();
    const w = controller.work(); jobs[0].resolve(2); await w;
    assert.equal(output.work, 'Cancelled: 2 / 50');
});
test('genuine failure remains visible', async () => {
    const {controller, jobs, output} = harness();
    const w = controller.work(); jobs[0].reject(new Error('backend failure')); await w;
    assert.match(output.work, /Operation failed: backend failure/);
});
test('repeated cancel and stale progress are ignored', async () => {
    const {controller, jobs, output} = harness();
    const w = controller.work(); controller.cancel(); controller.cancel();
    controller.progress({jobId:'job',completed:1,total:50});
    assert.equal(output.work,'Cancelling...'); await w;
    assert.equal(jobs[0].cancellations(),1);
    const next = controller.work(); jobs[1].resolve(50); await next;
    assert.equal(output.work, 'Finished: 50');
});

test('early cancel waits for the correct registration acknowledgement', async () => {
    const {controller, jobs, output} = harness();
    const work = controller.work(); controller.cancel(); controller.cancel();
    controller.progress({jobId:'foreign',completed:1,total:50});
    assert.equal(jobs[0].cancellations(),0);
    assert.equal(output.busy,true);
    controller.progress({jobId:'job',completed:1,total:50});
    await work;
    assert.equal(jobs[0].cancellations(),1);
    assert.equal(output.work,'Cancelled');
});
test('completion without acknowledgement does not strand a queued cancel', async () => {
    const {controller, jobs, output} = harness();
    const work = controller.work(); controller.cancel();
    jobs[0].resolve(50); await work;
    assert.equal(jobs[0].cancellations(),0);
    assert.equal(output.work,'Finished: 50');
    assert.equal(output.busy,false);
});
