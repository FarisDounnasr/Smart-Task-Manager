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
| TECH-001 | Business logic is coupled with terminal input and output. | 1.3 |
| TECH-002 | Importing task_manager automatically loads stored task data. | 1.3 |
| TECH-003 | Tasks do not have permanent unique identifiers. | 1.4 |
| TECH-004 | Completion history and last completion dates contain overlapping information. | 1.4 |
| TECH-005 | Input validation is incomplete, including task titles and recurrence intervals. | 1.5 |
| TECH-006 | Loaded JSON data is not validated against a task data model. | 1.6 |
| TECH-007 | File writes are not atomic, creating a risk of data corruption if interrupted. | 1.6 |

These findings originate from static code review.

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

The baseline test suite currently contains 51 passing test cases.

Passing baseline tests do not indicate that all known defects
have been resolved or that the application is free of vulnerabilities.