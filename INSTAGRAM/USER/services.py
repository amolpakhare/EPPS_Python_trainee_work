from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from ..database import get_db
from . import models, schemas
from ..POST import models as post_models
from ..LIKE import models as like_models
from ..COMMENT import models as comment_models
#for authentication following needs
from ..VSECURITY import utils
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm


def create_user_register(user: schemas.Create_User, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The User ID Already Exists"
        )
    hash_pass = utils.get_password_hash(user.password)
    user_info = models.User(
        username=user.username,
        email=user.email,
        password=hash_pass,
        full_name=user.full_name,
        dob=user.dob,
        profile_description=user.profile_description,
        created_at=user.created_at
    )
    db.add(user_info)
    db.commit()
    db.refresh(user_info)
    return {"message": "The Registration done Successfully"}

def login_user_profile(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(
        models.User.username == form_data.username).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The Credentials are Wrong")
    if not utils.verify_password(form_data.password,db_user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email or password"
        )
    access_token_expires = timedelta(minutes=utils.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = utils.create_access_token(
        data={"sub":db_user.username},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "Profile": {
            "id": db_user.id,
            "username": db_user.username,
            "email": db_user.email
        }
    }


def update_user_profile(user_data: schemas.Create_User, token: str, db: Session = Depends(get_db)):
    user_id = utils.verify_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid token")

    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found")

    db_user.username = user_data.username
    db_user.email = user_data.email
    db_user.password = utils.get_password_hash(user_data.password)
    db_user.full_name = user_data.full_name
    db_user.dob = user_data.dob
    db_user.profile_description = user_data.profile_description

    db.commit()
    db.refresh(db_user)
    return {"message": "The Profile Updated Successfully"}


def delete_user_profile(token: str, db: Session = Depends(get_db)):
    user_id = utils.verify_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid token")

    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not found")

    db.delete(db_user)
    db.commit()
    return {"message": "The Profile Deleted Successfully"}


def show_user_activity(id:int,db:Session):
    post = db.query(post_models.Post).filter(post_models.Post.user_id==id).all()
    likes = db.query(like_models.Like).filter(like_models.Like.user_id==id).all()
    comments = db.query(comment_models.Comment).filter(comment_models.Comment.user_id==id).all()

    return {
        "post":post,
        "likes":likes,
        "comments":comments
    }

def UserCondition(user_id:int,post_id:int,db:Session=Depends(get_db)):
    posts = db.query(post_models.Post).filter(post_models.Post.user_id==user_id,
                                                 post_models.Post.postid==post_id).first()
    if not posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Details not found")
    comments = db.query(comment_models.Comment.commentid, comment_models.Comment.commentdes).filter(comment_models.Comment.post_id==post_id).all()

    return {
        "user_id": user_id,
        "post_id": post_id,
        "comments": [{"id": c[0], "text": c[1]} for c in comments]
    }


#Based on User_ID All Related INfo will Show Based on Join
# def Show_data_by_Id(id: int, db: Session = Depends(get_db)):
#     result = db.query(
#         models.User.id.label("user_id"),
#         post_models.Post.postid.label("post_id"),
#         post_models.Post.postdes.label("postdes"),
#         comment_models.Comment.commentdes.label("comment"),
#         like_models.Like.likeid.label("like_id")
#     ).join(
#         post_models.Post, models.User.id == post_models.Post.user_id
#     ).outerjoin(
#         comment_models.Comment, models.User.id == comment_models.Comment.user_id
#     ).outerjoin(
#         like_models.Like, models.User.id == like_models.Like.user_id
#     ).filter(models.User.id == id).all()
#     return [dict(row._mapping) for row in result]


#By using the outerjoinand innerjoin #working
# def show_byid(id:int, db: Session):
#     result = db.query(
#         models.User.id.label("user_id"),
#         post_models.Post.postid.label("post_id"),
#         post_models.Post.postdes.label("postdes"),
#         comment_models.Comment.commentdes.label("comment"),
#         like_models.Like.likeid.label("like_id")
#     ).join(
#         post_models.Post, models.User.id == post_models.Post.user_id
#     ).outerjoin(
#         comment_models.Comment, post_models.Post.postid == comment_models.Comment.post_id
#     ).outerjoin(
#         like_models.Like, post_models.Post.postid == like_models.Like.post_id
#     ).filter(
#         models.User.id == id
#     ).all()

#     return [dict(row._mapping) for row in result]


#user who have post with likes but no commment its giving me the empty list

#show all user with their post  #working
# def show_all_user_with_post(db: Session = Depends(get_db)):
#     result = (
#         db.query(
#             models.User.id.label("user_id"),
#             models.User.full_name.label("username"),
#             post_models.Post.postdes.label("post_description"),
#             post_models.Post.postid.label("post_id"),
#         )
#         .join(post_models.Post, models.User.id == post_models.Post.user_id)
#         .all()
#     )
#     return [dict(row._mapping) for row in result]


#show all user and post include userwho dont have posts #working
# def all_user_with_postinclude_usernopost(db:Session=Depends(get_db)):
#     result = db.query(
#         models.User.id.label("user_id"),
#         models.User.username.label("username"),
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes")
#     ).outerjoin(
#         post_models.Post, models.User.id==post_models.Post.postid
#     ).all()

#     return [dict(row._mapping) for row in result]

#Show all post with their comments  #working
# def all_show_withtheir_comments(db:Session=Depends(get_db)):
#     result = db.query(
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes"),
#         comment_models.Comment.commentid.label("commentid"),
#         comment_models.Comment.commentdes.label("commentdes")
#     ).join(
#         comment_models.Comment, post_models.Post.postid == comment_models.Comment.post_id
#     ).all()
    
#     return [dict(row._mapping) for row in result]


#show all post with includeing that dont have any comment

# def all_post_includingthecomment(db:Session=Depends(get_db)):
#     result = db.query(
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes"),
#         comment_models.Comment.commentdes.label("commentdes")
#     ).outerjoin(
#         comment_models.Comment, post_models.Post.postid== comment_models.Comment.post_id
#     ).all()

#     return [dict(row._mapping) for row in result]



#show all users who have atleast one post
# def users_atleast_onepost(db:Session=Depends(get_db)):
#     result = db.query(
#         models.User.id.label("userid"),
#         models.User.username.label("username"),
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes")
#     ).join(
#         post_models.Post, models.User.id == post_models.Post.user_id
#     ).distinct().all()

#     return [dict(row._mapping) for row in result]
#you do this way but disticnt work on entire row but here we wont on column so it will give me all data not working

# Try with the groupby
#its working the show all users who written atleast one post
# def users_atleast_onepost(db:Session=Depends(get_db)):
#     result = db.query(
#         models.User.id.label("userid"),
#         models.User.username.label("username"),
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes")
#     ).join(
#         post_models.Post, models.User.id == post_models.Post.user_id
#     ).group_by(models.User.id,models.User.username).all()

#     return [dict(row._mapping) for row in result]

# show all user who have no post

# def show_alluserwhohavenopost(db:Session=Depends(get_db)):
#     result = db.query(
#         models.User.id.label("userid"),
#         models.User.username.label("username"),
#         post_models.Post.postid.label("postid")
#     ).join(
#         post_models.Post, models.User.id==post_models.Post.user_id
#     ).filter(post_models.Post.postid.is_(None)).all()

#     return [dict(row._mapping) for row in result]


#show all post and their like
# def show_all_post_andlikes(db:Session=Depends(get_db)):
#     result = db.query(
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes"),
#         like_models.Like.likeid.label("likeid")
#     ).outerjoin(
#         like_models.Like, post_models.Post.postid==like_models.Like.post_id
#     ).all()

#     return [dict(row._mapping) for row in result]

#show all post that have no likes

# def show_all_posthavenolikes(db:Session=Depends(get_db)):
#     result= db.query(
#         post_models.Post.postid.label("postid"),
#         post_models.Post.postdes.label("postdes"),
#         like_models.Like.likeid.label("likeid")
#     ).outerjoin(
#         like_models.Like, post_models.Post.postid==like_models.Like.post_id
#     ).filter(like_models.Like.likeid==None).all()
#     return [dict(row._mapping) for row in result]


#show all comments along with the post description they belong to 

def all_commentswithpostdes(db:Session=Depends(get_db)):
    result = db.query(
        comment_models.Comment.commentid.label("comment_id"),
        comment_models.Comment.commentdes.label("commentdes"),
        post_models.Post.postdes.label('postdes')
    ).outerjoin(
        post_models.Post, comment_models.Comment.post_id==post_models.Post.postid
    ).all()

    return [dict(row._mapping) for row in result]

