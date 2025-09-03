from fastapi import FastAPI
from .database import get_db,Base,engine
from .USER import routers as user_router
from .POST import routers as post_router
from .LIKE import routers as like_router
from .COMMENT import routers as comment_router


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Instagram Clone App")

app.include_router(user_router.router)
app.include_router(post_router.router)
app.include_router(like_router.router)
app.include_router(comment_router.router)