"""Run all Python tests and emit an explicit machine-readable count summary."""
import json
from pathlib import Path
import sys
import unittest


def main():
    root = Path(__file__).resolve().parents[1]
    suite = unittest.defaultTestLoader.discover(str(root / 'tests'))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    counts = dict(ran=result.testsRun, failures=len(result.failures), errors=len(result.errors),
                  skipped=len(result.skipped), expected_failures=len(result.expectedFailures),
                  unexpected_successes=len(result.unexpectedSuccesses))
    counts['passed'] = counts['ran'] - sum(counts[k] for k in ('failures', 'errors', 'skipped', 'expected_failures', 'unexpected_successes'))
    print('PYTHON_COUNTS: ' + json.dumps(counts, sort_keys=True), flush=True)
    return 0 if result.wasSuccessful() and counts['ran'] else 1


if __name__ == '__main__':
    sys.exit(main())
