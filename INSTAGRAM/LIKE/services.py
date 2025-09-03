from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from ..database import get_db,Base
from ..POST import models as post_models 
from ..USER import models as user_models
from . import models
from . import schemas

def like_post(post_id:int,like:schemas.like_created,db:Session,current_user:user_models.User):
    post= db.query(post_models.Post).filter(post_models.Post.postid==post_id,
                                            post_models.Post.user_id==current_user.id).first()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post not found")
    
    existing_like = db.query(models.Like).filter(models.Like.post_id==like.post_id).first()

    if existing_like:
        raise HTTPException(status_code=400, detail="Already liked")
    
    new_like = models.Like(user_id = current_user.id,post_id =like.post_id)
    db.add(new_like)
    db.commit()
    db.refresh(new_like)
    return new_like
