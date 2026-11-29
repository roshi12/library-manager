# Team requirements crosswalk

The exact wording comes from section 1 of the 29 November Library Manager SQE Project Log. The log marks FR1–FR13 as draft for team approval. Sultan’s runs used application commit `df9d9c8`. Team-reported evidence is identified separately.

| Team ID | Draft requirement: the system shall… | Test or owner | Evidence and limits |
| --- | --- | --- | --- |
| FR1 | after signing in from a book page, return the visitor to that page | CIR-B01 · UC03-A1 | Failed on Sultan’s baseline. The guest went to the catalogue. Roshan’s log reports a pass on the separate DEF-005 fix branch. |
| FR2 | when an eligible member borrows a title with an available copy, save an active loan due 14 days later and mark the copy on loan | CIR-B01 · UC03-M/A2 · live HTTP readback | Active loan and copy state passed. Sultan checked that the saved due date survived readback. Roshan’s UC01-M verifies the 14-day interval. |
| FR3 | refuse a loan, saving nothing, when the member has 5 active loans, an overdue loan or an unpaid fine | CIR-B02 · active-loan boundary and borrow rules · UC03-E1/E2 | Mixed. The cap, unpaid fine, and past-due ACTIVE cases passed. A persisted OVERDUE loan still allowed a write (LM-SQ-01). |
| FR4 | refuse a loan to a deactivated account or an expired membership; a membership is valid on its expiry date | CIR-B02 · test_membership_boundary | Expiry before, on, and after today passed. The deactivated-account refusal is in the team white-box evidence. |
| FR5 | while members are waiting for a title, let only the first in the queue borrow it and mark that reservation fulfilled | CIR-B03 · test_borrow_business_rules | Owner and another member each exercised with one waiting entry. Fulfillment passed. Ordering among multiple waiting members was outside these cases. |
| FR6 | when no copy is available, refuse the loan and let an active member join the waiting queue | CIR-B03 · test_borrow_business_rules[no_copy] | Borrow refusal and unchanged state passed. Roshan’s UC01-A2 covers joining the queue. |
| FR7 | record the return of an open loan (return date, loan returned, copy available) and refuse a second return | CIR-R01 and CIR-R03 · UC04-M/E1 · live HTTP readback | Passed. Return date and state persisted, the copy became available, and a second return failed without another write. |
| FR8 | create one pending fine of 0.50 per day overdue for a late return, and none for a return on or before the due date | CIR-R02 · test_return_fine_boundary · UC04-A1 | Amount, one-fine limit, and no fine on or before the due date passed. Roshan’s UC02-M checks that the fine starts pending. |
| FR9 | on return, hold the title for the first waiting member for 3 days; an expired hold loses its priority | CIR-R04 · test_single_copy_retry_and_staff_return | Setting three-day expiry passed. The team log lists separate expiration tests. Sultan’s run did not test priority after expiry. |
| FR10 | let staff mark a pending fine paid with the payment date; a fine that is not pending cannot be paid or waived | Roshan · UC02-M and UC02-E2 | The project log reports passing payment and already-paid refusal scenarios. It lists a team white-box test of the pending-only state transition. |
| FR11 | let only an administrator waive a fine, and not let a member pay one | Roshan · UC02-A3, UC02-E3, UC02-E4 | The log reports passing scenarios for admin waiver, member payment denial, and librarian waiver denial. |
| FR12 | let a member return their own loan but not another member's; staff may return any loan | CIR-R03 · test_return_decision_matrix · UC04-M/A2 | Owner, another member, and librarian passed against PostgreSQL. Roshan’s route-level tests also cover admin. |
| FR13 | show only the signed-in user's own records on My loans, My reservations and My account | Roshan · FR13-1 through FR13-3 | The project log records all three personal-page tests failing for a librarian (DEF-003). |

Sultan’s evidence: [API run](evidence/review/api/pytest.txt), [live HTTP and PostgreSQL readback](evidence/review/api/live-http.json), [browser report](evidence/review/browser/playwright-report/index.html). Team references: [FR12 route tests](https://github.com/roshi12/library-manager/blob/12ba4c5ce066612abd3ade54384f1845796b35f9/tests/team/test_return_access.py), [FR13 results](https://github.com/roshi12/library-manager/issues/3#issuecomment-7255260200).

Replay, recovery, and performance remain traceable through CIR-B04, CIR-X01, and CIR-X02. The draft assigns no dedicated FR ID to those criteria.

## Business rule references verified in team use cases

These are the repository’s **BR** labels. They provide a cross-reference independent of the FR numbering.

| Team rule | Sultan’s circulation evidence |
| --- | --- |
| BR1 · Maximum five active loans | CIR-B02, `test_active_loan_boundary`, UC03-E2 |
| BR2 · Active account and unexpired membership | CIR-B02, `test_membership_boundary` covers the expiry-day boundary |
| BR4 · Late return incurs 0.50 per day | CIR-R02, `test_return_fine_boundary`, UC04-A1 |
| BR5 · First member in reservation queue has priority | CIR-B03, `test_borrow_business_rules` owner and foreign queue cases |
| BR6 · New borrow marks a copy on loan and sets a 14-day due date | CIR-B01, `test_generated_book_input` and the live API record cover persistence and the on-loan state. Roshan’s UC01 explicitly covers the 14-day rule. |
| BR7 · One successful return per loan | CIR-R03, repeat-return API cases, UC04-E1 |
| BR8 · Queue head gets a three-day hold after return | CIR-R04, `test_single_copy_retry_and_staff_return` checks the pending reservation expiry. |

BR3 (pending fine eligibility for payment or waiver) and BR9 (staff payment and admin-only waiver) are covered by Roshan’s UC02 design and are outside Sultan’s execution results.

Team sources: [UC01 borrow](https://github.com/roshi12/library-manager/blob/12ba4c5ce066612abd3ade54384f1845796b35f9/tests/team/e2e/UC01-borrow-a-book.md), [UC02 return and fine](https://github.com/roshi12/library-manager/blob/12ba4c5ce066612abd3ade54384f1845796b35f9/tests/team/e2e/UC02-process-a-return.md).

## Shared defect reference

Sultan’s LM-SQ-05 and the team’s [DEF-005](https://github.com/roshi12/library-manager/issues/6) describe the same guest-login redirect. The failure in [Sultan’s browser evidence](evidence/review/browser/playwright-report/index.html) is a baseline observation. The proposed change is on [pull request #7](https://github.com/roshi12/library-manager/pull/7). No retest on that branch is included in Sultan’s results.
