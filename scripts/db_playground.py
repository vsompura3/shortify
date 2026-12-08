
from uuid import uuid4

from sqlalchemy import select

from app.database import Session
from app.models.url import URL


short_code = f"learn-{uuid4().hex[:8]}"

# Begin a transaction and automatically close the session.
with Session.begin() as session:

    # CREATE
    new_url = URL(
        original_url="https://www.google.com",
        short_code=short_code,
    )

    session.add(new_url)
    session.flush()

    print("Created URL:", new_url.id, new_url.short_code)

    # READ
    saved_url = session.scalar(
        select(URL).where(URL.short_code == short_code)
    )

    print("Retrieved URL:", saved_url.original_url)

    # UPDATE
    saved_url.original_url = "https://www.github.com"

    session.flush()

    print("Updated URL:", saved_url.original_url)

    # DELETE
    session.delete(saved_url)

    session.flush()

    print("URL deleted successfully!")

print("Transaction completed!")
