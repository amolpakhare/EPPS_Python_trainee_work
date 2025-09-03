from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class BaseClass(BaseModel):
    postdes :str
    image_url :str
    user_id : int
    
class Create_post(BaseClass):
    created_at : datetime

class UpdatePost(BaseModel):
    postdes:Optional[str]
    image_url:Optional[str]
    updated_at :datetime

class PostResponse(BaseClass):
    post_id :int
    user_id : int
    created_at : datetime

    class Config:
        orm_mode = True
