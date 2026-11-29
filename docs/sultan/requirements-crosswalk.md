# Team requirements crosswalk

Application evidence remains tied to `df9d9c8`. The team identifiers below were checked separately against the subsequently published repository refs.

## Verified functional requirement IDs

| Team ID | Requirement in repository | Sultan’s evidence | Team source |
| --- | --- | --- | --- |
| FR12 | A member can return their own loan. Another member is denied. A librarian or administrator can return a member’s loan. | CIR-R03 and `test_return_decision_matrix` cover the owner, another member, and librarian over real PostgreSQL. UC04-M covers owner return and UC04-A2 covers librarian return. The administrator has a route-level test in Roshan’s suite. | [FR12 source at 12ba4c5](https://github.com/roshi12/library-manager/blob/12ba4c5ce066612abd3ade54384f1845796b35f9/tests/team/test_return_access.py) |
| FR13 | My Loans, My Reservations, and My Account show only the signed-in user’s records, including for staff. | Sultan’s UC03 and UC04 runs do not exercise staff filtering across these pages. Roshan reported that all three dedicated cases, FR13-1 through FR13-3, fail for a librarian while DEF-003 is open. | [FR13 source at c2a8965](https://github.com/roshi12/library-manager/blob/c2a896569a6e7fd258f32ec826bbdec7e9aad61f/tests/team/e2e/fr13-personal-pages.spec.ts) · [Roshan’s test result on DEF-003](https://github.com/roshi12/library-manager/issues/3#issuecomment-7255260200) |

FR1–FR11 were unavailable in the published branch contents and issue or pull request descriptions. The available GitHub credential cannot read Projects. The corresponding cells in [Sultan’s traceability matrix](traceability.csv) remain open until the exact numbered requirements are available.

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
