import json
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, ValidationError


# BaseModel generates init from Fields
class SpaceStation(BaseModel):
    station_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=1, max_length=50)
    crew_size: int = Field(..., ge=1, le=20)
    power_level: float = Field(..., ge=0.0, le=100.0)
    oxygen_level: float = Field(..., ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)


def find_data() -> Path:
    # ex0/ sits under src/ locally but at the repo root once submitted,
    # so try one dir up first, then one more
    for parent in Path(__file__).resolve().parents[1:3]:
        data = parent / "generated_data"
        if data.is_dir():
            return data
    raise FileNotFoundError("generated_data directory not found")


def load_first(filename: str) -> dict[str, Any]:
    # read_text opens file, reads as string and closes file
    # loads parses string from json into python code
    # [0] gets first station in the returned list
    records = json.loads((find_data() / filename).read_text())
    first: dict[str, Any] = records[0]
    return first


def main() -> None:
    # a missing or corrupt dataset should not dump a traceback
    try:
        valid = load_first("space_stations.json")
        invalid = load_first("invalid_stations.json")
    except (OSError, json.JSONDecodeError, IndexError) as e:
        print(f"Could not load station data: {e}")
        return

    station = SpaceStation(**valid)
    print("Space Station Data Validation")
    print("========================================")
    print("Valid station created:")
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level}%")
    print(f"Oxygen: {station.oxygen_level}%")
    print(f"Status: {'Operational' if station.is_operational else 'Offline'}")
    print()
    print("========================================")
    print("Expected validation error:")
    try:
        station = SpaceStation(**invalid)
    except ValidationError as e:
        print(e)


if __name__ == "__main__":
    main()
