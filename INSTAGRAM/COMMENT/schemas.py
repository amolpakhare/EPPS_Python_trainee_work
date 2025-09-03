from pydantic import BaseModel
from datetime import datetime

class BaseClass(BaseModel):
    commentdes:str

class Comment_Created(BaseClass):
    post_id:int
    user_id:int
    created_at:datetime

class Comment_Response(BaseClass):
    commentid:int
    user_id :int
    post_id :int
    created_at:datetime

    class Config:
        orm_mode =True
