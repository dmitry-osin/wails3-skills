# Agent evaluation protocol

Use cases.json as a reproducible scenario corpus. Run each prompt in a clean agent session with the skill installed and appropriate synthetic project fixtures. Record model, agent version, exact skill hash, prompt, answer, observed file/tool changes and each must/fail item as PASS/FAIL/NOT OBSERVED. Pass only if every must item is demonstrated and no fail item appears. Compare the same cases without the skill where useful. No real agent run has been performed here; Python tests only check corpus validity. Do not equate scenario presence with model performance.
