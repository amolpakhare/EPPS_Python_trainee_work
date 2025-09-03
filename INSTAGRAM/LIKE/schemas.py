from pydantic import BaseModel
from datetime import datetime

class BaseClass(BaseModel):
    post_id:int

class like_created(BaseClass):
    like_at:datetime

class like_response(BaseClass):
    likeid:int
    user_id:int
    like_at:datetime

    class Config:
        orm_mode = True
    