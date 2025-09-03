from . import services,models,schemas
from ..database import get_db,Base
from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from ..VSECURITY import utils
from ..USER import models as user_models

router = APIRouter(prefix="/post", tags=["Post"])

# @router.post("/creation")
# def Create_post(user_id:int,post:schemas.Create_post,db:Session=Depends(get_db)):
#     return services.CreatePost(user_id,post,db)

@router.post("/creation")
def create_post(post: schemas.Create_post,db: Session = Depends(get_db),current_user: user_models.User = Depends(utils.get_current_user)):
    return services.CreatePost(post, db, current_user)

@router.put("/users/posts/{post_id}")
def update_post(post_id: int, post: schemas.UpdatePost, db: Session = Depends(get_db),current_user:user_models.User=Depends(utils.get_current_user)):
    return services.UpdatePost(post_id, post, db, current_user)


@router.delete("/users/posts/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db),current_user:user_models.User=Depends(utils.get_current_user)):
    return services.DeletePost(post_id, db,current_user)


@router.get("/show")
def Watch_post(user_id:int,post_id:int,db:Session=Depends(get_db)):
    return services.Postwatch(user_id,post_id,db)

# @router.put("/users/{user_id}/posts/{post_id}")
# def update_post(user_id: int, post_id: int, post: schemas.UpdatePost, db: Session = Depends(get_db)):
#     return services.UpdatePost(user_id, post_id, post, db)


# @router.delete("/users/{user_id}/posts/{post_id}")
# def delete_post(user_id: int, post_id: int, db: Session = Depends(get_db)):
#     return services.DeletePost(user_id, post_id, db)
