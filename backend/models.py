from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    username: str
    password: str

class Train(BaseModel):
    train_id: str
    name: str
    source: str
    destination: str
    available_seats: int

class Booking(BaseModel):
    user: str
    train_id: str