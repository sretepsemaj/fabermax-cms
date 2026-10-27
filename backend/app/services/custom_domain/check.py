from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.custom_domain import CustomDomainCheck
from app.services.custom_domain.errors import custom_domain_missing
from app.services.custom_domain.mail import check_mail, read_mail_servers
from app.services.custom_domain.queries import pages_host
from app.services.custom_domain.records import check_records
from app.services.export.targets import get_publish_target


def check_custom_domain(db: Session) -> CustomDomainCheck:
    """Look the domain up in public DNS and say what is right and what is missing."""
    target = get_publish_target(db)
    if target is None or not target.custom_domain:
        raise custom_domain_missing()
    domain = target.custom_domain
    records = check_records(domain, pages_host(target))
    mail_now = read_mail_servers(domain)
    if target.custom_domain_mx_json is None and mail_now is not None:
        # DNS could not be read when the domain was saved: this is the first reading.
        target.custom_domain_mx_json = mail_now
        db.commit()
    mail = check_mail(domain, target.custom_domain_mx_json, mail_now)
    ready = all(record.ok for record in records if record.required) and not any(
        record.found and not record.ok for record in records
    )
    if ready:
        message = (
            f"DNS for {domain} is right. In the repository on GitHub, open Settings, then Pages, and tick "
            "Enforce HTTPS once GitHub offers it; that can take up to a day."
        )
    else:
        to_fix = sum(1 for record in records if not record.ok and (record.required or record.found))
        message = (
            f"{to_fix} record(s) still need changing at the company where {domain} is registered. "
            "DNS changes can take a few hours to show here."
        )
    return CustomDomainCheck(domain=domain, ready=ready, records=records, mail=mail, message=message)
