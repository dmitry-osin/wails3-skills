// @ts-check
import { errorMessage, progressText } from './view.js';

/** @typedef {PromiseLike<number> & {cancel: () => void | PromiseLike<void>}} WorkCall */
/** @typedef {{greet:(name:string)=>PromiseLike<string>, work:(id:string,steps:number)=>WorkCall, id:()=>string, isCancellation:(error:unknown)=>boolean, greetStatus:(text:string)=>void, workStatus:(text:string)=>void, busy:(value:boolean)=>void}} Ports */
/** @typedef {{id:string,call:WorkCall,started:boolean,cancelling:boolean,sent:boolean}} Job */
/** @param {Ports} ports */
export function createController(ports) {
    let generation = 0;
    let disposed = false;
    const steps = 50;
    /** @type {Job | null} */
    let active = null;

    /** @param {string} name */
    async function greet(name) {
        if (disposed) return;
        const current = ++generation;
        try {
            const result = await ports.greet(name);
            if (!disposed && current === generation) ports.greetStatus(result);
        } catch (error) {
            if (!disposed && current === generation) ports.greetStatus(errorMessage(error));
        }
    }

    async function work() {
        if (disposed || active) return;
        ports.busy(true);
        try {
            const id = ports.id();
            active = {id, call: ports.work(id, steps), started: false, cancelling: false, sent: false};
            const result = await active.call;
            if (!disposed) ports.workStatus(result < steps ? `Cancelled: ${result} / ${steps}` : `Finished: ${result}`);
        } catch (error) {
            if (!disposed) ports.workStatus(ports.isCancellation(error) ? 'Cancelled' : errorMessage(error));
        } finally {
            active = null;
            if (!disposed) ports.busy(false);
        }
    }

    /** @param {unknown} data */
    function progress(data) {
        const job = active;
        if (disposed || !job) return;
        const text = progressText(data, job.id);
        if (!text) return;
        job.started = true;
        if (job.cancelling) {
            sendCancellation(job);
            return;
        }
        ports.workStatus(text);
    }

    function cancel() {
        const job = active;
        if (!job) return;
        if (!job.cancelling) {
            job.cancelling = true;
            if (!disposed) ports.workStatus('Cancelling...');
        }
        // A cancel request can arrive before Wails registers the original call.
        // The first valid progress event acknowledges registration. Disposal is
        // best effort because the WebView may disappear before another event.
        if (job.started || disposed) sendCancellation(job);
    }

    /** @param {Job} job */
    function sendCancellation(job) {
        if (job.sent) return;
        job.sent = true;
        void requestCancellation(job);
    }

    /** @param {Job} job */
    async function requestCancellation(job) {
        try {
            await job.call.cancel();
        } catch (error) {
            if (!disposed && active === job) {
                job.cancelling = false;
                job.sent = false;
                ports.workStatus(errorMessage(error));
            } else {
                console.error('Cancellation request failed:', error);
            }
        }
    }

    function dispose() {
        if (disposed) return;
        disposed = true;
        cancel();
    }

    return {greet, work, progress, cancel, dispose};
}
