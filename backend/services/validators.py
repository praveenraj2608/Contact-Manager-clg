import re
from typing import Any

PHONE_ALLOWED_CHARS_RE = re.compile(r"^\+?[\d\s\-().]+$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

MIN_NAME_LENGTH = 2
MAX_NAME_LENGTH = 100
MIN_PHONE_DIGITS = 7
MAX_PHONE_DIGITS = 15
MAX_EMAIL_LENGTH = 254
MAX_NOTES_LENGTH = 500


class AppError(Exception):
    """Base application error carrying HTTP status code and optional details."""

    status_code: int = 400

    def __init__(self, message: str, details: dict[str, str] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ValidationError(AppError):
    status_code = 400


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


def normalize_phone(raw_phone: str) -> str:
    """Return canonical digits-only form (with leading '+' if international)."""
    stripped = raw_phone.strip()
    digits = "".join(ch for ch in stripped if ch.isdigit())
    if stripped.startswith("+"):
        return f"+{digits}"
    return digits


def validate_name(value: Any) -> str:
    if not isinstance(value, str):
        raise ValidationError("Validation failed.", {"name": "Name is required."})
    name = " ".join(value.strip().split())
    if not name:
        raise ValidationError("Validation failed.", {"name": "Name is required."})
    if CONTROL_CHARS_RE.search(name):
        raise ValidationError(
            "Validation failed.", {"name": "Name contains invalid characters."}
        )
    if len(name) < MIN_NAME_LENGTH:
        raise ValidationError(
            "Validation failed.",
            {"name": f"Name must be at least {MIN_NAME_LENGTH} characters."},
        )
    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(
            "Validation failed.",
            {"name": f"Name must be at most {MAX_NAME_LENGTH} characters."},
        )
    return name


def validate_phone(value: Any) -> tuple[str, str]:
    """Validate phone number and return (display_phone, normalized_phone)."""
    if not isinstance(value, str):
        raise ValidationError(
            "Validation failed.", {"phone": "Phone number is required."}
        )
    phone = value.strip()
    if not phone:
        raise ValidationError(
            "Validation failed.", {"phone": "Phone number is required."}
        )
    if not PHONE_ALLOWED_CHARS_RE.match(phone):
        raise ValidationError(
            "Validation failed.",
            {
                "phone": (
                    "Phone number can only contain digits, spaces, "
                    "dashes, parentheses, dots, and an optional leading '+'."
                )
            },
        )
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < MIN_PHONE_DIGITS or len(digits) > MAX_PHONE_DIGITS:
        raise ValidationError(
            "Validation failed.",
            {
                "phone": (
                    f"Phone number must contain between {MIN_PHONE_DIGITS} "
                    f"and {MAX_PHONE_DIGITS} digits."
                )
            },
        )
    if len(set(digits)) == 1:
        raise ValidationError(
            "Validation failed.",
            {"phone": "Please enter a valid phone number."},
        )
    if phone.count("(") != phone.count(")"):
        raise ValidationError(
            "Validation failed.",
            {"phone": "Phone number has unmatched parentheses."},
        )
    return phone, normalize_phone(phone)


def validate_email(value: Any) -> str:
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        raise ValidationError(
            "Validation failed.", {"email": "Email must be a valid string."}
        )
    email = value.strip().lower()
    if not email:
        return ""
    if len(email) > MAX_EMAIL_LENGTH or not EMAIL_RE.match(email):
        raise ValidationError(
            "Validation failed.", {"email": "Please enter a valid email address."}
        )
    return email


def validate_notes(value: Any) -> str:
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        raise ValidationError(
            "Validation failed.", {"notes": "Notes must be text."}
        )
    notes = value.strip()
    if CONTROL_CHARS_RE.search(notes):
        raise ValidationError(
            "Validation failed.", {"notes": "Notes contain invalid characters."}
        )
    if len(notes) > MAX_NOTES_LENGTH:
        raise ValidationError(
            "Validation failed.",
            {"notes": f"Notes must be at most {MAX_NOTES_LENGTH} characters."},
        )
    return notes


def validate_contact_payload(
    payload: Any, existing: dict[str, Any] | None = None, partial: bool = False
) -> dict[str, str]:
    """Validate create or update payload, collecting all field errors at once."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    errors: dict[str, str] = {}
    cleaned: dict[str, str] = {}

    def run(field: str, fn, raw_value: Any):
        try:
            return fn(raw_value)
        except ValidationError as exc:
            errors.update(exc.details)
            return None

    # Name
    if not partial or "name" in payload:
        name = run("name", validate_name, payload.get("name"))
        if name is not None:
            cleaned["name"] = name
    elif existing:
        cleaned["name"] = existing["name"]

    # Phone
    if not partial or "phone" in payload:
        phone_result = run("phone", validate_phone, payload.get("phone"))
        if phone_result is not None:
            cleaned["phone"], cleaned["normalized_phone"] = phone_result
    elif existing:
        cleaned["phone"] = existing["phone"]
        cleaned["normalized_phone"] = normalize_phone(existing["phone"])

    # Email
    if "email" in payload:
        email = run("email", validate_email, payload.get("email"))
        if email is not None:
            cleaned["email"] = email
    elif existing:
        cleaned["email"] = existing.get("email", "")
    else:
        cleaned["email"] = ""

    # Notes
    if "notes" in payload:
        notes = run("notes", validate_notes, payload.get("notes"))
        if notes is not None:
            cleaned["notes"] = notes
    elif existing:
        cleaned["notes"] = existing.get("notes", "")
    else:
        cleaned["notes"] = ""

    if errors:
        raise ValidationError("Please fix the highlighted fields.", errors)

    return cleaned
