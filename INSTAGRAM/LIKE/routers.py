from . import services,models,schemas
from ..database import get_db,Base
from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from ..VSECURITY import utils
from ..USER import models as user_models

router = APIRouter(prefix="/Like",tags=["Like"])

@router.post("/created")
def like_Post(post_id:int,like:schemas.like_created,db:Session=Depends(get_db),current_user: user_models.User=Depends(utils.get_current_user)):
    return services.like_post(post_id,like,db,current_user)

