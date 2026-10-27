from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db import get_db
from app.schemas.api_response import ApiAction, ApiMeta, ApiResponse
from app.schemas.custom_domain import (
    CustomDomain,
    CustomDomainCheckData,
    CustomDomainData,
    CustomDomainUpdate,
)
from app.services.custom_domain.check import check_custom_domain
from app.services.custom_domain.commands import clear_custom_domain, set_custom_domain
from app.services.custom_domain.queries import get_custom_domain

router = APIRouter()

RESOURCE = "admin.custom_domain"


def custom_domain_meta(action: ApiAction) -> ApiMeta:
    return ApiMeta(resource=RESOURCE, action=action)


def _domain_response(domain: CustomDomain, action: ApiAction) -> ApiResponse[CustomDomainData]:
    return ApiResponse(ok=True, data=CustomDomainData(custom_domain=domain), meta=custom_domain_meta(action), error=None)


@router.get(
    "",
    response_model=ApiResponse[CustomDomainData],
    summary="Get the site's own domain",
    name="admin.custom_domain:get",
)
def get_domain(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[CustomDomainData]:
    return _domain_response(get_custom_domain(db), "get")


@router.put(
    "",
    response_model=ApiResponse[CustomDomainData],
    summary="Set the domain the site's GitHub Pages answer at",
    name="admin.custom_domain:update",
)
def put_domain(
    payload: CustomDomainUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[CustomDomainData]:
    return _domain_response(set_custom_domain(db, payload.domain), "update")


@router.delete(
    "",
    response_model=ApiResponse[CustomDomainData],
    summary="Go back to the github.io address",
    name="admin.custom_domain:delete",
)
def delete_domain(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[CustomDomainData]:
    return _domain_response(clear_custom_domain(db), "delete")


@router.post(
    "/check",
    response_model=ApiResponse[CustomDomainCheckData],
    summary="Check the domain's DNS and email records",
    name="admin.custom_domain:status",
)
def post_domain_check(
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[CustomDomainCheckData]:
    result = check_custom_domain(db)
    return ApiResponse(ok=True, data=CustomDomainCheckData(result=result), meta=custom_domain_meta("status"), error=None)
