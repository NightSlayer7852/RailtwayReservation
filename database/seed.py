import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parent / "data.json"


def main():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    trains = data.get("trains", [])
    payload = {
        "users": data.get("users", []),
        "trains": trains,
        "bookings": data.get("bookings", []),
    }

    with DATA_FILE.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=4)

    print("Database file normalized successfully.")


if __name__ == "__main__":
    main()
