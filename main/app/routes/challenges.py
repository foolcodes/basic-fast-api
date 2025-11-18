from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import uuid

from ..db import get_async_session, Challenge

router = APIRouter(
    prefix="",
    tags=["Challenges"]
)


@router.post("/api/create-challenge")
async def create_challenge(user_id: str, title: str, aim: str, current_day: int, session : AsyncSession = Depends(get_async_session)):
    try:
        user_uuid = uuid.UUID(user_id)
        search_query = (select(Challenge).where(Challenge.user_id == user_uuid).where(Challenge.status == "active"))
        result = await session.execute(search_query)
        is_active_challenge = result.scalar_one_or_none()


        if is_active_challenge:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already has an ongoing challenge",
            )
        
        new_challenge = Challenge(
            user_id=user_id,
            title=title,
            aim=aim,
            status="active",
            current_day = current_day
        )

        session.add(new_challenge) 
        await session.commit()      
        await session.refresh(new_challenge)

        return {
            "message": "Challenge created successfully",
            "challenge_id": str(new_challenge.id),
            "title": new_challenge.title,
            "aim": new_challenge.aim,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating challenge: {str(e)}")


@router.get("/api/challenges")
async def get_challenges():
    pass



@router.delete("/api/{id}")
async def delete_challenge(id:str, session: AsyncSession = Depends(get_async_session)):
    try:
        query = (select(Challenge).where(Challenge.id == id))
        result = await session.execute(query)
        challenge = result.scalar_one_or_none()

        if not challenge:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No challenge found with that id")
        
        await session.delete(challenge)
        session.commit()

        return {"message": "Challenge deleted successfully", "challenge_id": str(id)}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting challenge: {str(e)}")



@router.get("/api/get-aim")
async def get_aim():
    pass


@router.get("/api/{id}")
async def get_challenge_data_from_id():
    pass


@router.post("/api/update-note")
async def update_note():
    pass

