from auth import router as auth_router
from fastapi import FastAPI
from routes import trains, bookings, users

app = FastAPI()

app.include_router(auth_router, tags=["Auth"])
app.include_router(trains.router, prefix="/trains", tags=["Trains"])
app.include_router(bookings.router, prefix="/bookings", tags=["Bookings"])
app.include_router(users.router, prefix="/users", tags=["Users"])

@app.get("/")
def root():
    return {"message": "Railway API Running"}