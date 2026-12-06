// @ts-check
/** @param {unknown} value @returns {string} */
export function errorMessage(value) {
    return value instanceof Error ? 'Operation failed: ' + value.message : 'Operation failed';
}
/** @param {unknown} value @param {string} jobId @returns {string | null} */
export function progressText(value, jobId) {
    if (!value || typeof value !== 'object') return null;
    if (!('jobId' in value) || value.jobId !== jobId) return null;
    if (!('completed' in value) || !('total' in value)) return null;
    if (typeof value.completed !== 'number' || typeof value.total !== 'number') return null;
    if (!Number.isInteger(value.completed) || !Number.isInteger(value.total)) return null;
    if (value.completed < 0 || value.total < 1 || value.completed > value.total) return null;
    return `${value.completed} / ${value.total}`;
}
