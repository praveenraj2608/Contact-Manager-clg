from typing import Any

from repositories.contact_repository import ContactRepository
from services.validators import (
    ConflictError,
    NotFoundError,
    validate_contact_payload,
)


class ContactService:
    """Business logic layer for managing contacts."""

    def __init__(self, repository: ContactRepository | None = None):
        self.repository = repository or ContactRepository()

    def list_contacts(
        self, query: str | None = None, sort: str = "name"
    ) -> dict[str, Any]:
        allowed_sorts = {"name", "newest", "oldest"}
        safe_sort = sort if sort in allowed_sorts else "name"
        contacts = self.repository.list_contacts(query=query, sort=safe_sort)
        return {"contacts": contacts, "total": len(contacts)}

    def get_contact(self, contact_id: int) -> dict[str, Any]:
        contact = self.repository.get_by_id(contact_id)
        if not contact:
            raise NotFoundError(f"Contact with id {contact_id} not found.")
        return contact

    def create_contact(self, payload: Any) -> dict[str, Any]:
        data = validate_contact_payload(payload)
        duplicate = self.repository.get_by_normalized_phone(data["normalized_phone"])
        if duplicate:
            raise ConflictError(
                "A contact with this phone number already exists.",
                {"phone": f"Already saved under '{duplicate['name']}'."},
            )
        return self.repository.create(
            name=data["name"],
            phone=data["phone"],
            normalized_phone=data["normalized_phone"],
            email=data["email"],
            notes=data["notes"],
        )

    def update_contact(
        self, contact_id: int, payload: Any, partial: bool = False
    ) -> dict[str, Any]:
        existing = self.repository.get_by_id(contact_id)
        if not existing:
            raise NotFoundError(f"Contact with id {contact_id} not found.")

        data = validate_contact_payload(payload, existing=existing, partial=partial)
        duplicate = self.repository.get_by_normalized_phone(
            data["normalized_phone"], exclude_id=contact_id
        )
        if duplicate:
            raise ConflictError(
                "Another contact already uses this phone number.",
                {"phone": f"Already saved under '{duplicate['name']}'."},
            )

        updated = self.repository.update(
            contact_id=contact_id,
            name=data["name"],
            phone=data["phone"],
            normalized_phone=data["normalized_phone"],
            email=data["email"],
            notes=data["notes"],
        )
        if not updated:
            raise NotFoundError(f"Contact with id {contact_id} not found.")
        return updated

    def delete_contact(self, contact_id: int) -> dict[str, Any]:
        deleted = self.repository.delete(contact_id)
        if not deleted:
            raise NotFoundError(f"Contact with id {contact_id} not found.")
        return {"deleted": True, "id": contact_id}
