"""Seed deterministic scenarios in a fresh, dedicated synthetic database."""

import asyncio
import json

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models import BookCopy
from app.models.loan import LoanStatus
from app.models.member import MemberRole
from tests.team.sultan.fixture import make_book, make_loan, require_local_database, synthetic_member


async def seed() -> None:
    require_local_database()
    scenarios = {
        "borrow-main": (None, 1),
        "borrow-login": (None, 1),
        "borrow-multi": (None, 2),
        "borrow-overdue": (None, 1),
        "borrow-limit": (None, 1),
        "return-main": (-14, 1),
        "return-late": (2, 1),
        "return-staff": (-14, 1),
        "return-stale": (-14, 1),
        "return-missing": (-14, 1),
        "perf": (-14, 1),
    }
    result = {}
    async with AsyncSessionLocal() as session:
        staff = synthetic_member("staff")
        staff.role = MemberRole.LIBRARIAN
        session.add(staff)
        for key, (late, quantity) in scenarios.items():
            member = synthetic_member(key)
            session.add(member)
            book = await make_book(session, key, quantity)
            copies = (
                await session.scalars(
                    select(BookCopy).where(BookCopy.book_id == book.id).order_by(BookCopy.id)
                )
            ).all()
            loan = None
            if late is not None:
                status = LoanStatus.OVERDUE if key == "return-late" else LoanStatus.ACTIVE
                loan = await make_loan(session, copies[0], member, late, status)
            if key in {"borrow-overdue", "borrow-limit"}:
                count = 1 if key == "borrow-overdue" else 5
                for index in range(count):
                    support = await make_book(session, f"{key}-{index}")
                    copy = await session.scalar(
                        select(BookCopy).where(BookCopy.book_id == support.id)
                    )
                    await make_loan(session, copy, member, 1 if count == 1 else -14)
            result[key] = {
                "email": member.email,
                "member": member.id,
                "book": book.id,
                "title": book.title,
                "copy": copies[0].id,
                "copies": quantity,
                "loan": loan.id if loan else None,
            }
        await session.commit()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(seed())
