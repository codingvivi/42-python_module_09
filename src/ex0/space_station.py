import json
from datetime import datetime
from pathlib import Path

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


# get file path, make it absolute, two dirs up, then the actual folder
DATA = Path(__file__).resolve().parents[2] / "generated_data"


def main() -> None:
    # read_text opens file, reads as string and closes file
    # loads parses string from json into python code
    # [0] gets first station in the returned list
    valid = json.loads((DATA / "space_stations.json").read_text())[0]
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
    invalid = json.loads((DATA / "invalid_stations.json").read_text())[0]
    try:
        station = SpaceStation(**invalid)
    except ValidationError as e:
        print(e)


if __name__ == "__main__":
    main()
