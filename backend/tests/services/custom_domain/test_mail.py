from __future__ import annotations

from app.services.custom_domain.mail import check_mail

MAIL = ["mailserver.purelymail.com"]


def test_same_mail_servers_are_unchanged() -> None:
    assert check_mail("example.com", MAIL, MAIL).status == "unchanged"


def test_no_mail_servers_before_or_now_means_nothing_to_protect() -> None:
    assert check_mail("example.com", [], []).status == "none"


def test_lost_mail_servers_warn_that_email_will_bounce() -> None:
    mail = check_mail("example.com", MAIL, [])

    assert mail.status == "changed"
    assert "bounce" in mail.message


def test_different_mail_servers_name_old_and_new() -> None:
    mail = check_mail("example.com", MAIL, ["mx.elsewhere.example"])

    assert mail.status == "changed"
    assert "mx.elsewhere.example" in mail.message and MAIL[0] in mail.message


def test_unreadable_dns_claims_nothing() -> None:
    assert check_mail("example.com", MAIL, None).status == "unknown"
