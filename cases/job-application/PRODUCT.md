# Job application

## Current position

The candidate wants to control how applications are sent for openings found
by [job search](../job-search/PRODUCT.md). Prepare a tailored resume and cover
letter using the candidate's actual experience. Keep drafts distinct from
submitted applications. Use submission after approval by default (D2).

Use the selected opening from the
[first release walkthrough](../job-search/PRODUCT.md#first-release-d48).

## Decision history

| ID and date | Decision confirmed in the candidate interview | Risk and next check |
| --- | --- | --- |
| D1 - 2026-12-26 | Support switching among the three [submission modes](GLOSSARY.md) and assigning modes by category. | An unintended submission could disclose personal information. D2 sets the default. Automatic criteria remain open. No live submission is authorized by this decision. |
| D2 - 2026-12-26 | Default to submission after approval when no category override applies. Prepare a tailored resume and cover letter, then offer Approve and send, Edit and Reject in Telegram. | A draft may change during review. Verify that only explicit approval of the current application permits delivery. |

## Proposed check for D1

Use synthetic openings and simulated delivery. For manual submission, verify
that preparation ends with documents for the candidate. For submission after
approval, verify that approving one draft releases only that application.
For automatic submission, test a match and a near miss against the same
explicit criteria. Only the match should reach simulated delivery.

## Proposed check for D2

Use a synthetic opening with no category override and simulated delivery.
Verify that the draft stays pending without a response. Editing returns the
updated draft for review. Rejection ends the review without sending anything.
Approving the current draft sends only that version once.
