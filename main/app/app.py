from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.db import User, Challenge, ChallengeData, get_async_session, create_db_and_tables
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
import uuid
from jose import jwt
from passlib.context import CryptContext
from app.routes import challenges
from pydantic import BaseModel
from datetime import datetime, timedelta



class Signup(BaseModel):
    email: str
    name: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str


JWT_SECRET = "SECRET"
ALGORITHM = "HS256"
ACCESS_TOKEN_IN_MINUTES = 30

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "token")

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(challenges.router)

def verify_password(plain_password, hashed_password):
    return password_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    
    return password_context.hash(password)

async def get_user(email:str, session:AsyncSession):
    print(email, "email")
    try:
        query = (select(User).where(User.email == email))
        user = await session.execute(query)
        result = user.scalar_one_or_none()
      
        print(result, "result")
        if result is None:
            return None
        
        return result
    
    except Exception as e:
        return None

async def authenticate_user(email: str, password:str, session: AsyncSession):
    user = await get_user(email, session)
    if not user:
        return False
    
    if not verify_password(password, user.password):
        return False
    
    return user

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    error_to_send = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise error_to_send
    except Exception:
        raise error_to_send
    
    user = get_user(email)
    if user is None:
        raise error_to_send

    return user
    
@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_async_session)):
    user = await authenticate_user(form_data.username, form_data.password, session)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect mail or password")
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/signup")
async def user_sign_up(payload:Signup, session: AsyncSession = Depends(get_async_session)):
    hashed_password = get_password_hash(payload.password)
    user = User(name=payload.name, email=payload.email, password= hashed_password)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return {"message": "User created successfully", "user_id": str(user.id)}
