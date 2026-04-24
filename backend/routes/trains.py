from fastapi import APIRouter
from db import trains_collection

router = APIRouter()

@router.get("/")
def search_trains(source: str, destination: str):
    trains = list(trains_collection.find({
        "source": source,
        "destination": destination
    }, {"_id": 0}))
    
    return trains


@router.get("/availability/{train_id}")
def check_availability(train_id: str):
    train = trains_collection.find_one({"train_id": train_id}, {"_id": 0})
    
    if not train:
        return {"error": "Train not found"}
    
    return {
        "train_id": train_id,
        "available_seats": train["available_seats"]
    }