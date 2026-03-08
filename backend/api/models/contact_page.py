from __future__ import annotations

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.db import Base
from api.models.mixins import TimestampMixin


class ContactPage(Base, TimestampMixin):
    __tablename__ = "contact_page"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    intro_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    intro_value: Mapped[str] = mapped_column(Text, nullable=False, default="")

    name_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    name_label: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    name_value: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_label: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    email_value: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    phone_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    phone_label: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    phone_display: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    phone_tel: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    address_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    address_label: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    address_line1: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    address_line2: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    address_city: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    address_state: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    address_zip: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    address_country: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    hours_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    hours_label: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_mon: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_tue: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_wed: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_thu: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_fri: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_sat: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    hours_sun: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    social_links_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    show_map_link: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    show_contact_form: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
