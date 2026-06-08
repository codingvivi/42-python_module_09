import json
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Self

from pydantic import BaseModel, Field, ValidationError, model_validator


class ContactType(StrEnum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(..., min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(..., min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(..., ge=0.0, le=10.0)
    duration_minutes: int = Field(..., ge=1, le=1440)
    witness_count: int = Field(..., ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def validate_contact(self) -> Self:
        errors: tuple[tuple[bool, str], ...] = (
            (not self.contact_id.startswith("AC"), "ID must start with AC"),
            (
                self.contact_type == "physical" and not self.is_verified,
                "Physical contact not verified",
            ),
            (
                self.contact_type == "telepathic" and self.witness_count < 3,
                "Telepath contact has <3 witnesses",
            ),
            (
                self.signal_strength > 7.0 and not self.message_received,
                "Signal strenght > 7.0 missing message",
            ),
        )
        errors_found: tuple[str, ...] = tuple(msg for e, msg in errors if e)
        if errors_found:
            raise ValueError(": ".join(errors_found))
        return self


DATA = Path(__file__).resolve().parents[2] / "generated_data"


def main() -> None:
    valid = json.loads((DATA / "alien_contacts.json").read_text())[0]
    contact = AlienContact(**valid)

    print("Alien Contact Log Validation")
    print("========================================")
    print("Valid contact report:")
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    print(f"Message: {contact.message_received!r}")
    print()

    invalid = json.loads((DATA / "invalid_contacts.json").read_text())[0]

    print("========================================")
    print("Expected validation error:")
    try:
        AlienContact(**invalid)
    except ValidationError as e:
        print(e)


if __name__ == "__main__":
    main()
