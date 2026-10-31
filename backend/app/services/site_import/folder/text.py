"""A page's words from a plain text file, without the logins people keep in their notes.

Paragraphs are separated by a blank line; a short first line without a full
stop is the page's heading. A folder sent by a customer is their working
notes, so a paragraph with an email address, or a line that is one word
mixing letters and digits ("D0ttieg1rl!"), is left out, never published:
those are logins and passwords. A contact page keeps its email addresses.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.schemas.site_import import ImportBlock

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_SECRET_WORD = re.compile(r"^(?=\S*\d)(?=\S*[A-Za-z])\S{6,}$")
_HEADING_MAX = 60


@dataclass
class PageWords:
    blocks: list[ImportBlock] = field(default_factory=list)
    emails: list[str] = field(default_factory=list)
    left_out: int = 0


def page_words(text: str, *, keep_emails: bool = False) -> PageWords:
    words = PageWords()
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text.replace("\r\n", "\n")) if part.strip()]
    for index, paragraph in enumerate(paragraphs):
        found = EMAIL.findall(paragraph)
        lines = [line.strip() for line in paragraph.splitlines()]
        secret = any(_SECRET_WORD.match(line) and not (keep_emails and EMAIL.fullmatch(line)) for line in lines)
        if secret or (found and not keep_emails):
            words.left_out += 1
            continue
        words.emails += [email for email in found if email not in words.emails]
        if not EMAIL.sub("", paragraph).strip():
            continue
        single = " ".join(line.strip() for line in paragraph.splitlines())
        heading = index == 0 and len(single) <= _HEADING_MAX and not single.endswith((".", "!", "?"))
        words.blocks.append(ImportBlock(type="heading" if heading else "paragraph", text=single))
    return words
