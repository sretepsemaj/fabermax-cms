"""Whether moving the website left the domain's email where it was."""
from __future__ import annotations

from app.schemas.custom_domain import MailCheck
from app.services.custom_domain import lookup


def read_mail_servers(domain: str) -> list[str] | None:
    """The domain's mail servers, or None when DNS could not be read."""
    return lookup.records(domain, "MX")


def check_mail(domain: str, before: list[str] | None, now: list[str] | None) -> MailCheck:
    """Compare the mail servers seen when the domain was added with today's."""
    if now is None:
        return MailCheck(status="unknown", before=before, now=[], message="DNS did not answer for the email records. Try again in a minute.")
    if before is None or before == now:
        if not now:
            return MailCheck(status="none", before=before, now=now, message=f"{domain} has no email set up, so there is none to protect.")
        return MailCheck(
            status="unchanged", before=before, now=now, message=f"Email for {domain} still goes to {', '.join(now)}. Leave those MX records alone."
        )
    if not now:
        message = f"{domain} lost its email records. Email to {domain} will bounce: add back the MX records for {', '.join(before)}."
    elif not before:
        message = f"{domain} now has email records ({', '.join(now)}). Fine if you just set up email."
    else:
        message = (
            f"Email for {domain} now goes to {', '.join(now)} instead of {', '.join(before)}. "
            "If you did not mean to move your email, put the old MX records back."
        )
    return MailCheck(status="changed", before=before, now=now, message=message)
