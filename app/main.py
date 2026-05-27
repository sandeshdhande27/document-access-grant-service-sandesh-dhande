from fastapi import FastAPI

from app.api.seed import router as seed_router
from app.api.grants import router as grants_router

app = FastAPI()

app.include_router(seed_router)
app.include_router(grants_router)



@app.get("/")
async def root():

    return {
        "message": "Document Access Grant Service Running"
    }