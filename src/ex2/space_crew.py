import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Callable, Self

from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(str, Enum):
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
        errors: tuple[tuple[bool, str], ...] = (
            (not self.mission_id.startswith("M"), "ID must start with M"),
            (
                not any(member.rank in required_rank for member in self.crew),
                f"Crew missing at least one of either: {required_rank}",
            ),
            (
                self.duration_days > 365
                and sum(m.years_experience >= 5 for m in self.crew) * 2 < len(self.crew),
                "Long missions (>365 days) need 50% crew with 5+ years experience",
            ),
            (
                not all(m.is_active for m in self.crew),
                "All crew members must be active",
            ),
        )
        errors_found: tuple[str, ...] = tuple(msg for e, msg in errors if e)
        if errors_found:
            raise ValueError(": ".join(errors_found))
        return self


DATA = Path(__file__).resolve().parents[2] / "generated_data"


def main() -> None:
    valid = json.loads((DATA / "space_missions.json").read_text())[0]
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
        SpaceMission(**invalid)
    except ValidationError as e:
        print(e)


if __name__ == "__main__":
    main()
