from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from ..database import get_db,Base
from . import services
from . import models
from . import schemas
from INSTAGRAM.USER import models as user_models

# def CreatePost(user_id:int,post:schemas.Create_post,db:Session=Depends(get_db)):
#     user = db.query(user_models.User).filter(user_models.User.id == user_id).first()
#     if not user:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={"message":"The user not Exists"})
    
#     post_add = models.Post(
#                             postdes = post.postdes,
#                             image_url = post.image_url,
#                             user_id = user_id,
#                             created_at = post.created_at
#     )
#     db.add(post_add)
#     db.commit()
#     db.refresh(post_add)
#     return post_add


def CreatePost(post:schemas.Create_post,db:Session,current_user: user_models.User):
    post_add = models.Post(
                            postdes = post.postdes,
                            image_url = post.image_url,
                            user_id = current_user.id,
                            created_at = post.created_at
    )
    db.add(post_add)
    db.commit()
    db.refresh(post_add)
    return post_add

def UpdatePost(post_id:int,post:schemas.UpdatePost,db:Session,current_user: user_models.User):
    post_1 = db.query(models.Post).filter(models.Post.user_id==current_user.id,models.Post.postid==post_id).first()
    if not post_1:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail={"message":"The Post not Exists"})
    post_1.postdes = post.postdes
    post_1.image_url = post.image_url
    post_1.created_at = post.updated_at

    db.commit()
    db.refresh(post_1)
    return {"messagge":"The Updation done Successful"}

def DeletePost(post_id: int, db: Session,current_user:user_models.User):
    post_1 = db.query(models.Post).filter(       
        models.Post.user_id == current_user.id,
        models.Post.postid == post_id     
    ).first()

    if not post_1:
        raise HTTPException(
            status_code=404,
            detail={"message": "The Post does not exist"}
        )

# def UpdatePost(user_id:int,post_id:int,post:schemas.UpdatePost,db:Session=Depends(get_db)):
#     post_1 = db.query(models.Post).filter(models.Post.user_id==user_id,models.Post.postid==post_id).first()
#     if not post_1:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail={"message":"The Post not Exists"})
#     post_1.postdes = post.postdes
#     post_1.image_url = post.image_url
#     post_1.created_at = post.updated_at

#     db.commit()
#     db.refresh(post_1)
#     return {"messagge":"The Updation done Successful"}

def Postwatch(user_id:int,post_id:int,db:Session=Depends(get_db)):
    post_1 = db.query(models.Post).filter(models.Post.postid==post_id,models.Post.user_id==user_id).first()
    return post_1

# def DeletePost(user_id: int, post_id: int, db: Session = Depends(get_db)):
#     post_1 = db.query(models.Post).filter(       
#         models.Post.user_id == user_id,
#         models.Post.postid == post_id     
#     ).first()

#     if not post_1:
#         raise HTTPException(
#             status_code=404,
#             detail={"message": "The Post does not exist"}
#         )

    db.delete(post_1)
    db.commit()
    return {"message": "The deletion was successful"}
    