// FR13: "My loans", "My reservations" and "My account" show only the signed-in
// user's own records. Expected behaviour is assumption A7 in the test basis.
// These tests are expected to fail while DEF-003 is open.
// The interface is in Spanish, so the expected texts are Spanish.
import { expect, test, type Page } from '@playwright/test'

import { LibraryApi, type Loan, type TestBook, type TestMember } from './support/api'
import { makeOverdue } from './support/db'

let api: LibraryApi

test.beforeEach(({ request }) => {
  api = new LibraryApi(request)
})

async function logIn(page: Page, account: TestMember) {
  await page.goto('/login')
  await page.getByLabel('Correo electrónico').fill(account.email)
  await page.getByLabel('Contraseña').fill(account.password)
  await page.getByRole('button', { name: 'Entrar', exact: true }).click()
  await expect(page.getByRole('link', { name: 'Mis préstamos' })).toBeVisible()
}

async function openPage(page: Page, name: 'Mis préstamos' | 'Mis reservas' | 'Mi cuenta') {
  await page.getByRole('link', { name, exact: true }).click()
  await expect(page.getByRole('heading', { name, level: 1 })).toBeVisible()
}

function rowWith(page: Page, text: string) {
  return page.getByRole('listitem').filter({ hasText: text })
}

/** A new librarian with no records, and a member whose records must stay private. */
async function twoPeople() {
  const librarian = await api.createLibrarian()
  const other = await api.createMember()
  return { librarian, other }
}

/** A loan returned three days late, which leaves a pending fine. */
async function lateReturn(borrower: TestMember, book: TestBook): Promise<Loan> {
  const loan = await api.borrow(borrower, book)
  makeOverdue(loan.id, 3)
  await api.returnLoan(loan)
  return loan
}

// Each test first waits for the librarian's own record, so that the list has
// loaded before it checks that the other member's record is absent. The own
// record is created last, so it is on the first page of the list.

test('FR13-1 My loans shows only the signed-in librarian\'s loans', async ({ page }) => {
  const { librarian, other } = await twoPeople()
  const otherBook = await api.createBookWithOneCopy()
  const ownBook = await api.createBookWithOneCopy()
  await api.borrow(other, otherBook)
  await api.borrow(librarian, ownBook)
  await logIn(page, librarian)

  await openPage(page, 'Mis préstamos')

  await expect(rowWith(page, ownBook.title)).toBeVisible()
  await expect(rowWith(page, otherBook.title)).toHaveCount(0)
})

test('FR13-2 My reservations shows only the signed-in librarian\'s reservations', async ({ page }) => {
  const { librarian, other } = await twoPeople()
  const holder = await api.createMember()
  const otherBook = await api.createBookWithOneCopy()
  const ownBook = await api.createBookWithOneCopy()
  // A title can only be reserved when no copy is free.
  await api.borrow(holder, otherBook)
  await api.borrow(holder, ownBook)
  await api.reserve(other, otherBook)
  await api.reserve(librarian, ownBook)
  await logIn(page, librarian)

  await openPage(page, 'Mis reservas')

  await expect(rowWith(page, ownBook.title)).toBeVisible()
  await expect(rowWith(page, otherBook.title)).toHaveCount(0)
})

test('FR13-3 My account shows only the signed-in librarian\'s fines', async ({ page }) => {
  const { librarian, other } = await twoPeople()
  const otherLoan = await lateReturn(other, await api.createBookWithOneCopy())
  const ownLoan = await lateReturn(librarian, await api.createBookWithOneCopy())
  await logIn(page, librarian)

  await openPage(page, 'Mi cuenta')

  await expect(rowWith(page, `Préstamo #${ownLoan.id} ·`)).toBeVisible()
  await expect(rowWith(page, `Préstamo #${otherLoan.id} ·`)).toHaveCount(0)
})
