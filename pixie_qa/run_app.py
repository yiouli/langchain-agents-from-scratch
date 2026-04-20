import asyncio

import pixie
from pydantic import BaseModel


class AppArgs(BaseModel):
    author: str
    to: str
    subject: str
    email_thread: str


class AppRunnable(pixie.Runnable[AppArgs]):
    """Drives the email_assistant graph for tracing and evaluation.

    Invokes the real entry point — email_assistant.invoke() — with the
    supplied email fields assembled into the expected email_input dict.
    """

    @classmethod
    def create(cls) -> "AppRunnable":
        return cls()

    async def run(self, args: AppArgs) -> None:
        from email_assistant.email_assistant import email_assistant

        email_input = {
            "author": args.author,
            "to": args.to,
            "subject": args.subject,
            "email_thread": args.email_thread,
        }
        await asyncio.to_thread(
            email_assistant.invoke,
            {"email_input": email_input},
        )
