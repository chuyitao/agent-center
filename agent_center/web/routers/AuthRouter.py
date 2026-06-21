from fastapi import APIRouter
from openai import BaseModel
from dao import app_dao

auth_router=APIRouter()




class AuthChatRequest(BaseModel):
    app_key:str
    app_secret:str




@auth_router.post("/token")
async def create_token(req:AuthChatRequest):
    return app_dao.create_token(req.app_key,req.app_secret)


































