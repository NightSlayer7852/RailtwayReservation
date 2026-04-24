from fastapi import APIRouter
from db import bookings_collection, trains_collection

router = APIRouter()

@router.get("/{username}/bookings")
def get_user_bookings(username: str):
    bookings = list(bookings_collection.find(
        {"user": username},
        {"_id": 0}
    ))
    
    for booking in bookings:
        train_id = booking.get("train_id")
        if train_id:
            train = trains_collection.find_one({"train_id": train_id}, {"_id": 0})
            if train:
                booking["train_name"] = train.get("name")
                booking["source"] = train.get("source")
                booking["destination"] = train.get("destination")
    
    return bookings