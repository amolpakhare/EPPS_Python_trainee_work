from sqlalchemy import Column, Integer, String, ForeignKey,DateTime
from sqlalchemy.orm import relationship
from ..database import Base

class Post(Base):
    __tablename__ = "posts"

    postid = Column(Integer,primary_key=True,index=True)
    postdes = Column(String,nullable=False)
    image_url = Column(String)
    created_at = Column(DateTime)
    user_id = Column(Integer,ForeignKey("users.id"))

    user = relationship("User",back_populates="post")
    like = relationship("Like",back_populates="post")
    comment = relationship("Comment",back_populates="post", cascade="all, delete")