from . import services,models,schemas
from ..database import get_db,Base
from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from ..VSECURITY import utils
from ..USER import models as user_models

router = APIRouter(prefix="/Comment",tags=["Comment"])

@router.post("/created")
def comment_created(comment:schemas.Comment_Created,db:Session=Depends(get_db),current_user:user_models.User=Depends(utils.get_current_user)):
    return services.Comment_creation(comment,db,current_user)


@router.get("/show")
def get_comment(post_id:int,db:Session=Depends(get_db)):
    return services.get_comment(post_id,db)