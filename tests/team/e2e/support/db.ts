// Test setup that the API does not offer: making a loan overdue.
// It runs SQL in the local database container started by docker compose.
import { execFileSync } from 'node:child_process'
import { resolve } from 'node:path'

const PROJECT_ROOT = resolve(__dirname, '../../../..')
const LOAN_PERIOD_DAYS = 14

/** Moves a loan into the past so that it is `daysLate` days overdue today. */
export function makeOverdue(loanId: number, daysLate: number): void {
  if (!Number.isInteger(loanId) || !Number.isInteger(daysLate)) {
    throw new Error('The loan id and the number of days must be whole numbers.')
  }
  const sql =
    `UPDATE loans SET loan_date = CURRENT_DATE - ${LOAN_PERIOD_DAYS + daysLate}, ` +
    `due_date = CURRENT_DATE - ${daysLate} WHERE id = ${loanId}`
  const output = execFileSync(
    'docker',
    ['compose', 'exec', '-T', 'db', 'psql', '-U', 'postgres', '-d', 'library',
      '-v', 'ON_ERROR_STOP=1', '-c', sql],
    { cwd: PROJECT_ROOT, encoding: 'utf8' },
  )
  if (!output.includes('UPDATE 1')) {
    throw new Error(`Loan ${loanId} was not made overdue: ${output}`)
  }
}
