from fastapi import FastAPI, UploadFile, Form, Depends
from app.db import User, get_async_session, create_db_and_tables
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

@app.post("/api/signup")
async def user_sign_up(email: str, name: str, session: AsyncSession = Depends(get_async_session)):
    user = User(name=name, email=email)
    session.add(user)
    await session.commit()
    await session.refresh()
    return {"message": "User created successfully", "user_id": str(user.id)}

@app.post("/api/challenges")
async def create_challenge():
    pass

@app.get("/api/challenges")
async def get_challenges():
    pass

@app.delete("/api/challenges/{id}")
async def delete_challenge(id:str):
    pass

@app.get("/api/challenges/get-aim")
async def get_aim():
    pass

@app.get("/api/challenges/{id}")
async def get_challenge_data_from_id():
    pass

@app.post("/api/challenges/update-note")
async def update_note():
    pass