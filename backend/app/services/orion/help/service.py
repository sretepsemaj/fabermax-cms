"""Help: questions about the admin answered in plain words, with a button to the right place.

Help explains; it never changes the site. When someone asks for a change to
a page, it offers to open that page with the request ready in Ask Orion
(for those who have it), or simply opens the page. Links are made by code
from the site's own pages and the screens in guide.py, never by the model.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

from sqlalchemy.orm import Session

from app.services.cms_pages.queries import list_admin_pages_db
from app.services.orion.model import run_orion_json_model

from .guide import GUIDE, SCREENS

SYSTEM_PROMPT = f"""You are Help, in the admin of a FaberMax website. People ask how to do things, what
something means, or for a change to their site. Answer briefly and plainly, in two to four short
sentences, as a friendly person who knows the admin well. Never claim to have changed anything:
Help explains and points the way. Return JSON only.

kind:
- "answer": a question about how something works or where to find it. Set screen to the screen
  that does it, when there is one, so a button can take them there; otherwise "".
- "change_page": a change to a page's content or sections ("remove the band on the home page",
  "move the press list up"). Set page_path to that page's path from pages (the page they are on
  when they say "this page"), and request to the change in their words, ready for Ask Orion. In
  answer, say Ask Orion on that page can do it.
- "open_screen": they want to go somewhere ("take me to the menu"): set screen.

Only use screens and page paths that are given. If you do not know, say so and suggest where to look.

{GUIDE}"""

RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["kind", "answer", "screen", "page_path", "request"],
    "properties": {
        "kind": {"type": "string", "enum": ["answer", "change_page", "open_screen"]},
        "answer": {"type": "string"},
        "screen": {"type": "string", "enum": ["", *SCREENS]},
        "page_path": {"type": "string"},
        "request": {"type": "string"},
    },
}


@dataclass
class HelpAnswer:
    answer: str
    action_label: str | None = None
    href: str | None = None
    # ask_orion: the button opens a page with the request in Ask Orion; open: it just goes there.
    action: str | None = None
    model_status: str = ""


def answer_help(db: Session, message: str, *, pathname: str, can_ask_orion: bool) -> HelpAnswer:
    pages = list_admin_pages_db(db)
    here = _page_here(pathname, pages)
    result = run_orion_json_model(
        model_input={
            "message": message.strip(),
            "where": {"screen_path": pathname, "page": {"title": here["title"], "path": here["path"]} if here else None},
            "pages": [{"path": page["path"], "title": page["title"]} for page in pages],
            "ask_orion_available": can_ask_orion,
        },
        response_name="help_answer",
        json_schema=RESPONSE_SCHEMA,
        system_prompt=SYSTEM_PROMPT,
    )
    output = result.output if result.status == "completed" and isinstance(result.output, dict) else None
    if output is None:
        return HelpAnswer(answer="Help is not available right now. The Pages screen is where most changes are made.",
                          action_label="Open Pages", href="/admin/pages", action="open", model_status=result.status)
    answer = HelpAnswer(answer=str(output.get("answer") or "").strip(), model_status=result.status)
    kind = output.get("kind")
    if kind == "change_page":
        page = next((item for item in pages if item["path"] == output.get("page_path")), None)
        if page is not None:
            request = str(output.get("request") or message).strip()[:1000]
            if can_ask_orion:
                answer.href = f"/admin/pages/{page['id']}?ask={quote(request)}"
                answer.action_label, answer.action = f"Open {page['title']} with Ask Orion", "ask_orion"
            else:
                answer.href, answer.action_label, answer.action = f"/admin/pages/{page['id']}", f"Open {page['title']}", "open"
            return answer
    screen = SCREENS.get(str(output.get("screen") or ""))
    if screen is not None and not _already_there(pathname, screen[0]):
        answer.href, answer.action_label, answer.action = screen[0], f"Open {screen[1]}", "open"
    return answer


def _page_here(pathname: str, pages: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The page being edited, when the person is on a page editor (/admin/pages/<id>)."""
    parts = pathname.strip("/").split("/")
    if len(parts) == 3 and parts[:2] == ["admin", "pages"] and parts[2].isdigit():
        return next((page for page in pages if page["id"] == int(parts[2])), None)
    return None


def _already_there(pathname: str, route: str) -> bool:
    """No button to the screen they are on (a page editor counts as Pages)."""
    here = pathname.rstrip("/") or "/admin"
    return here == route or (route != "/admin" and here.startswith(f"{route}/"))
