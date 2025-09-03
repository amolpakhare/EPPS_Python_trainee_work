from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from . import schemas, services
from ..VSECURITY import utils
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

router = APIRouter(prefix="/User", tags=["User"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/User/login")


@router.get("/Profile")
def user_activity(id:int,db:Session=Depends(get_db)):
    return services.show_user_activity(id,db)

@router.get("/SeeComments")
def Byuser(user_id:int,post_id:int,db:Session=Depends(get_db)):
    return services.UserCondition(user_id,post_id,db)

@router.get("/logic")
def By_user_activity(db:Session=Depends(get_db)):
    return services.all_commentswithpostdes(db)

@router.post("/register")
def registration(user: schemas.Create_User, db: Session = Depends(get_db)):
    return services.create_user_register(user, db)


@router.post("/login")
def login_user(user: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return services.login_user_profile(user, db)


@router.put("/update")
def profile_updation(user: schemas.Create_User,token:str=Depends(oauth2_scheme), db: Session = Depends(get_db)):
    return services.update_user_profile(user,token,db)


@router.delete("/delete")
def deletion_profile(token:str=Depends(oauth2_scheme),db: Session = Depends(get_db)):
    return services.delete_user_profile(token,db)


