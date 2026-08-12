from pydantic import BaseModel,EmailStr,ConfigDict

class UserBase(BaseModel):
    email:EmailStr
    full_name:str | None

class UserCreate(UserBase):
    password:str

class UserResponse(UserBase):
    id:int
    is_active:bool

    model_config=ConfigDict(from_attributes=True)


