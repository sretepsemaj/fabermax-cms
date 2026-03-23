from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.services.about_content import load_about_db, save_about_db
from app.services.about_portraits import delete_about_portrait_file, store_about_portrait

router = APIRouter()


@router.get("/about")
def get_about_admin(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return load_about_db(db)


@router.post("/about")
async def post_about_admin(
    request: Request,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON")

    save_about_db(db, data)
    return {"ok": True}


@router.post("/about/portrait/upload")
async def upload_about_portrait(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    personId: str = Form(...),
    file: UploadFile = File(...),
):
    raw = await file.read()
    portrait_path = store_about_portrait(person_id=personId, content_type=file.content_type, raw=raw)

    data = load_about_db(db)
    people = data.get("people") if isinstance(data, dict) else None
    if not isinstance(people, list):
        raise HTTPException(400, "Invalid people list")

    found = False
    for person in people:
        if isinstance(person, dict) and str(person.get("id") or "").strip() == str(personId).strip():
            person["portraitImageFile"] = portrait_path
            found = True
            break
    if not found:
        raise HTTPException(404, "Person not found")

    save_about_db(db, data)
    return {"ok": True, "portraitImageFile": portrait_path}


@router.post("/about/portrait/clear")
async def clear_about_portrait(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
    personId: str = Form(...),
):
    data = load_about_db(db)
    people = data.get("people") if isinstance(data, dict) else None
    if not isinstance(people, list):
        raise HTTPException(400, "Invalid people list")

    found = False
    for person in people:
        if isinstance(person, dict) and str(person.get("id") or "").strip() == str(personId).strip():
            person["portraitImageFile"] = ""
            found = True
            break
    if not found:
        raise HTTPException(404, "Person not found")

    delete_about_portrait_file(person_id=personId)
    save_about_db(db, data)
    return {"ok": True}


@router.get("/about/portrait/{person_id}")
def get_about_portrait(
    person_id: str,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
):
    data = load_about_db(db)
    people = data.get("people") if isinstance(data, dict) else None
    if not isinstance(people, list):
        raise HTTPException(400, "Invalid people list")

    for person in people:
        if isinstance(person, dict) and str(person.get("id") or "").strip() == str(person_id).strip():
            return {"ok": True, "portraitImageFile": str(person.get("portraitImageFile") or "")}
    raise HTTPException(404, "Person not found")
