from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.user import User
from app.schemas.user import UserCreate,UserResponse

router=APIRouter(prefix="/users", tags=["Users"])

@router.post("/",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
async def create_user(
        user_data:UserCreate,
        db:AsyncSession=Depends(get_db)
):
    #Checking if user already exists or not 
    query=select(User).where(User.email==user_data.email)
    result=await db.execute(query)
    existing_user=result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists"
        )

    new_user=User(
        email=user_data.email,
        hashed_password=user_data.password,
        full_name=user_data.full_name
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


@router.get("/{user_id}",response_model=UserResponse)
async def get_user(
        user_id:int,
        db:AsyncSession=Depends(get_db)
):
    user=await db.get(User,user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user
