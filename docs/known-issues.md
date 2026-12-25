# Known Issues and Technical Debt

This document records issues identified during the baseline
code review and automated testing of Smart Task Manager.

## Confirmed Issues

| ID | Issue | Target Stage |
|---|---|---|
| BUG-001 | Non-numeric input during task deletion raises an unhandled ValueError. | 1.5 |
| BUG-002 | Non-numeric input during task completion raises an unhandled ValueError. | 1.5 |
| BUG-003 | Loading corrupted JSON raises an unhandled JSONDecodeError. | 1.6 |
| BUG-004 | Invalid completion dates can cause recommendation generation to raise a ValueError. | 1.8 |

These behaviours are reproduced by automated baseline tests.
The tests will be updated when the corresponding defects are fixed.

## Architectural and Reliability Issues

| ID | Issue | Target Stage |
|---|---|---|
| TECH-005 | Input validation is incomplete, including task titles and recurrence intervals. | 1.5 |
| TECH-006 | Full field-level validation and user-facing storage error handling remain incomplete. Basic record structure and IDs are checked. | 1.6 |

These findings originate from static code review.

## Resolved Architectural Issues

| ID | Resolution | Stage |
|---|---|---|
| TECH-001 | Task creation, completion, deletion, search, history retrieval, and sorting now use reusable service functions; terminal rendering is in task_display.py. | 1.3 |
| TECH-002 | Task loading and terminal initialisation now occur only within main(), rather than at import time. Regression tests cover import isolation and startup. | 1.3 |
| TECH-003 | Tasks use UUIDs that persist across saves and reloads; legacy files are backed up before IDs are assigned. | 1.4 |
| TECH-004 | Last completion is derived from completion history instead of being independently mutable; JSON preserves the derived field for compatibility. | 1.4 |
| TECH-007 | Saves write and flush a temporary file before replacing the original. Concurrent writers are not supported. | 1.4 |

## Functional Limitations

| ID | Limitation | Target Stage |
|---|---|---|
| LIM-001 | Recurring task reactivation only runs at application startup. | 1.7 |
| LIM-002 | Recurring tasks without a valid interval cannot automatically reactivate. | 1.7 |
| LIM-003 | Reactivation does not update the original due date. | 1.7 |
| LIM-004 | Statistics identify a most active category even when there are zero completions. | 1.8 |
| LIM-005 | Recommendations include every active recurring task without assessing whether its interval has elapsed. | 1.8 |
| LIM-006 | Recommendations are not ranked by priority or personalised using learned user behaviour. | 1.8 / Stage 4 |

## Resolution Process

For each issue:

1. Reproduce and understand the existing behaviour.
2. Define the intended behaviour.
3. Implement the improvement.
4. Update or extend the automated tests.
5. Verify that no existing functionality has regressed.
6. Record the resolution in version control.

## Testing Status

The Stage 1.2 baseline contained 51 passing test cases. The Stage 1.3
refactoring expanded it to 82 passing test cases, including direct service and
CLI regression tests. Stage 1.4 extended the suite with model, migration,
identity, and storage failure tests (110 passing cases).

Passing baseline tests do not indicate that all known defects
have been resolved or that the application is free of vulnerabilities.
