import json
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Self

from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(StrEnum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def validate_mission(self) -> Self:

        required_rank: tuple[Rank, ...] = (Rank.COMMANDER, Rank.CAPTAIN)
        experienced = sum(m.years_experience >= 5 for m in self.crew)
        errors: tuple[tuple[bool, str], ...] = (
            (not self.mission_id.startswith("M"), "ID must start with M"),
            (
                not any(member.rank in required_rank for member in self.crew),
                "Mission must have at least one Commander or Captain",
            ),
            (
                self.duration_days > 365
                and experienced * 2 < len(self.crew),
                "Long missions (>365 days) need 50% crew "
                "with 5+ years experience",
            ),
            (
                not all(m.is_active for m in self.crew),
                "All crew members must be active",
            ),
        )
        errors_found: tuple[str, ...] = tuple(msg for e, msg in errors if e)
        if errors_found:
            raise ValueError("; ".join(errors_found))
        return self


def find_data() -> Path:
    # ex2/ sits under src/ locally but at the repo root once submitted,
    # so try one dir up first, then one more
    for parent in Path(__file__).resolve().parents[1:3]:
        data = parent / "generated_data"
        if data.is_dir():
            return data
    raise FileNotFoundError("generated_data directory not found")


def load_first(filename: str) -> dict[str, Any]:
    records = json.loads((find_data() / filename).read_text())
    first: dict[str, Any] = records[0]
    return first


def main() -> None:
    # a missing or corrupt dataset should not dump a traceback
    try:
        valid = load_first("space_missions.json")
    except (OSError, json.JSONDecodeError, IndexError) as e:
        print(f"Could not load mission data: {e}")
        return

    mission = SpaceMission(**valid)

    print("Space Mission Crew Validation")
    print("========================================")
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for m in mission.crew:
        print(f"- {m.name} ({m.rank.value}) - {m.specialization}")
    print()

    invalid = {
        "mission_id": "M2024_BAD",
        "mission_name": "Crewless Expedition",
        "destination": "Europa",
        "launch_date": "2026-01-01T00:00:00",
        "duration_days": 120,
        "crew": [
            {
                "member_id": "C001",
                "name": "Jane Doe",
                "rank": "lieutenant",
                "age": 35,
                "specialization": "Navigation",
                "years_experience": 8,
            },
            {
                "member_id": "C002",
                "name": "John Smith",
                "rank": "officer",
                "age": 40,
                "specialization": "Engineering",
                "years_experience": 12,
            },
        ],
        "budget_millions": 500.0,
    }

    print("========================================")
    print("Expected validation error:")
    try:
        SpaceMission.model_validate(invalid)
    except ValidationError as e:
        print(e)


if __name__ == "__main__":
    main()
