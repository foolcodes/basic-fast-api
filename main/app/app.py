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

@app.post("/user/{}")
async def user_sign_up(email: str, name: str, session: AsyncSession = Depends(get_async_session)):
    user = User(name=name, email=email)
    session.add(user)
    await session.commit()
    await session.refresh()
    return {"message": "User created successfully", "user_id": str(user.id)}


@app.get("/getAll")
async def get_data(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(User))
    data = [row[0] for row in result.all()]

    return data