from fastapi import APIRouter, HTTPException
from db import bookings_collection, trains_collection
from models import Booking
from utils import generate_pnr

router = APIRouter()

@router.post("/")
def book_ticket(booking: Booking):
    train = trains_collection.find_one({"train_id": booking.train_id})

    if not train:
        raise HTTPException(status_code=404, detail="Train not found")

    if train["available_seats"] <= 0:
        return {"message": "No seats available. Added to waiting list"}

    # Decrement seat (atomic update)
    trains_collection.update_one(
        {"train_id": booking.train_id, "available_seats": {"$gt": 0}},
        {"$inc": {"available_seats": -1}}
    )

    pnr = generate_pnr()

    booking_data = {
        "user": booking.user,
        "train_id": booking.train_id,
        "pnr": pnr,
        "status": "confirmed"
    }

    bookings_collection.insert_one(booking_data)

    return {
        "message": "Booking successful",
        "pnr": pnr
    }


@router.post("/cancel/{pnr}")
def cancel_ticket(pnr: str):
    booking = bookings_collection.find_one({"pnr": pnr})

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    bookings_collection.update_one(
        {"pnr": pnr},
        {"$set": {"status": "cancelled"}}
    )

    # increment seat back
    trains_collection.update_one(
        {"train_id": booking["train_id"]},
        {"$inc": {"available_seats": 1}}
    )

    return {"message": "Booking cancelled"} 