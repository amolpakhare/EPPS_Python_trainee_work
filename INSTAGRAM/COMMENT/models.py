from sqlalchemy import Column,DateTime,Integer, String, ForeignKey
from ..database import Base
from sqlalchemy.orm import relationship

class Comment(Base):
    __tablename__ = "Comments"

    commentid= Column(Integer,primary_key=True,index=True)
    commentdes = Column(String,nullable=False)
    created_at = Column(DateTime)
    user_id = Column(Integer,ForeignKey("users.id"))
    post_id = Column(Integer,ForeignKey("posts.postid"))

    post = relationship("Post",back_populates="comment")
    user = relationship("User",back_populates="comment")
    
