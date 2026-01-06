from fastapi import FastAPI
from app.core.db import Base, engine
from app.api import auth,youtube,export,ppt

app = FastAPI()

# ✅ This will auto-create tables if not present
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

# include routes
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(youtube.router,prefix="/youtube", tags=["videolink"])
app.include_router(export.router,prefix="/export", tags=["exportfiles"])
app.include_router(ppt.router,prefix="/ppt", tags=["createppt"])
