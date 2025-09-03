from sqlalchemy import Column, Integer, String,DateTime,Text, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer,primary_key=True,index=True)
    username = Column(String,unique=True,index=True)
    email = Column(String,unique=True,index=True)
    password = Column(String)
    full_name =Column(String)
    dob = Column(String)
    profile_description=Column(String)
    created_at = Column(DateTime)

    post = relationship("Post",back_populates="user")
    comment = relationship("Comment",back_populates="user",cascade="all, delete")
    like = relationship("Like",back_populates="user")




