from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from . import models
from . import schemas
from ..POST import models as post_models
from ..VSECURITY import utils
from ..USER import models as user_models

def Comment_creation(comment:schemas.Comment_Created,db:Session,current_user:user_models.User):
    post = db.query(post_models.Post).filter(post_models.Post.postid==comment.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="The Post Not found")
    new_comment = models.Comment(commentdes=comment.commentdes,
                                 created_at = comment.created_at,
                                 post_id = comment.post_id,
                                 user_id = current_user.id
                                 )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment

def get_comment(post_id:int,db:Session=Depends(get_db)):
    comment = db.query(models.Comment).filter(models.Comment.post_id==post_id).all()
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return comment

    
    