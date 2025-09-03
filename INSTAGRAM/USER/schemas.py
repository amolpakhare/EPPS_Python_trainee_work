from pydantic import BaseModel
from datetime import datetime


class BaseClass(BaseModel):
    username:str
    email:str
    full_name:str
    dob:str
    profile_description:str
    created_at:datetime

class Create_User(BaseClass):
    password:str

class Login_user(BaseModel):
    username:str
    password:str

class Response_User(BaseModel):
    id:int

    class Config:
        orm_mode = True

class UserActivity(BaseModel):
    user_id:int
    post_id:int
    postdes:str
    comment:str
    like_id:int 

    class Config:
        from_attributes=True

class Token(BaseModel):
    access_token:str
    token_type:str
