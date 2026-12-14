# Task 4 – Helper bug record

The following fixes are implemented in `agent_utils.py` and covered by regression tests. The exact starter file from the PDF attachment was inspected before changing it.

| # | Function | What goes wrong | Cause in starter code | Fix | How found |
|---|---|---|---|---|---|
| 1 | `parse_tool_call` | Nested JSON arguments are cut off at the first closing brace. | Uses `text.find("}")` instead of finding the matching outer brace. | Scan braces while respecting quoted strings and escapes; parse only the complete object. | Nested-object regression test. |
| 2 | `trim_history` | The system message can be removed. | Returns only the last `max_messages` entries. | Preserve message zero and append the newest remaining messages within the limit. | Test asserts system role remains first. |
| 3 | `should_stop` | Missing `tool_calls` raises an error and max-step boundary is off by one. | Indexes the key directly and checks `step > max_steps`. | Use `.get()` and stop at `step >= max_steps`. | Missing-key and boundary tests. |
| 4 | `is_repeated_call` | Different arguments for the same tool are incorrectly treated as a repeat. | Compares only tool names. | Compare both name and arguments. | Same-name/different-order-ID test. |
| 5 | `estimate_tokens` | Character counts are rounded down. | Uses integer floor division. | Use ceiling division via `math.ceil(len(text) / 4)`. | Five-character input must estimate to two tokens. |
| 6 | `redact_phone` | **No defect found in the attached starter copy.** | The supplied function already uses a 10-digit Indian mobile regex and preserves the last four digits with `[-4:]`. | Retained the correct implementation and added a regression test; did not invent a faulty change. | Compared the attached `agent_utils.py` with the written requirement and tested `9876543210 -> XXXXXX3210`. |

## Important assessment discrepancy

The PDF says there are six bugs, but the `agent_utils.py` actually embedded in the supplied PDF ZIP already implements the stated `redact_phone` behavior correctly. This project does not falsely claim that this function was broken. Ask the placement officer whether a different starter copy is intended. The required six separate `Fix:` commits cannot honestly be demonstrated from this copy unless the official source of the sixth bug is clarified.

## Required Git evidence

The assessment expects the original buggy helper file to be committed first, then one failing test and one `Fix:` commit per bug. That history must be created in the student's own Git repository as the work is performed. This generated folder does not fabricate that history.
