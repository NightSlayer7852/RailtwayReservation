import requests

BASE_URL = "http://127.0.0.1:8000"

# ---------------- AUTH ----------------
def register(username, password):
    return requests.post(f"{BASE_URL}/register", json={
        "username": username,
        "password": password
    }).json()

def login(username, password):
    return requests.post(f"{BASE_URL}/login", json={
        "username": username,
        "password": password
    }).json()


# ---------------- TRAINS ----------------
def search_trains(source, destination):
    return requests.get(
        f"{BASE_URL}/trains",
        params={"source": source, "destination": destination}
    ).json()

def check_availability(train_id):
    return requests.get(
        f"{BASE_URL}/trains/availability/{train_id}"
    ).json()


# ---------------- BOOKINGS ----------------
def book_ticket(username, train_id):
    return requests.post(
        f"{BASE_URL}/bookings",
        json={"user": username, "train_id": train_id}
    ).json()

def get_user_bookings(username):
    res = requests.get(f"{BASE_URL}/users/{username}/bookings")
    data = res.json()

    if isinstance(data, dict):
        data = data.get("bookings") or data.get("data") or data

    if isinstance(data, dict):
        data = [data]

    return data

def cancel_booking(pnr):
    return requests.post(
        f"{BASE_URL}/bookings/cancel/{pnr}"
    ).json()