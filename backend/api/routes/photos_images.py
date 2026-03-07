from fastapi import APIRouter, Body, Depends

from api.deps import require_admin
from api.services.photos_media import delete_image_files, get_image_meta, list_images_meta, update_image_meta

router = APIRouter()


@router.get("/images")
def list_images():
    return list_images_meta()


@router.get("/images/{file_base}")
def get_image(file_base: str, _: None = Depends(require_admin)):
    return get_image_meta(file_base)


@router.delete("/images/{file_base}")
def delete_image(file_base: str, _: None = Depends(require_admin)):
    return delete_image_files(file_base)


@router.patch("/images/{file_base}")
def patch_image(file_base: str, payload: dict = Body(...), _: None = Depends(require_admin)):
    return update_image_meta(file_base, payload)
