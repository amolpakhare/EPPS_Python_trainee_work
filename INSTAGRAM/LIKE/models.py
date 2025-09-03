from sqlalchemy import Column, Integer, String, ForeignKey,Nullable,DateTime
from sqlalchemy.orm import relationship
from ..database import Base

class Like(Base):
    __tablename__ = "likes"

    likeid = Column(Integer,primary_key=True,index=True)
    like_at = Column(DateTime)
    user_id = Column(Integer,ForeignKey("users.id"))
    post_id = Column(Integer,ForeignKey("posts.postid"))

    user = relationship("User",back_populates="like")
    post = relationship("Post",back_populates="like")