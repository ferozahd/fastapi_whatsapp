
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

from app.config.db import users_collection
from app.resources.user_post_resource import UserPostResource, UserLoginPostResource
from app.services.jwttoken_service import (
    create_access_token,
    decode_token
    )
from app.services.authentication_service import (
    get_password_hash,
    verify_password
)

from fastapi import Depends,HTTPException
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(
    prefix="",
    tags=["Users"]
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# ---------------- REGISTER ----------------
@router.post("/register")
def register(user: UserPostResource):
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="User already exists")

    users_collection.insert_one({
        "username": user.username,
        "password": get_password_hash(user.password)
    })
    return {"message": "User registered"}






# ---------------- LOGIN ----------------
@router.post("/login")
def login(user: UserLoginPostResource):
    db_user = users_collection.find_one({"username": user.username})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


# ---------------- AUTH DEP ----------------
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = decode_token(token)
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401)
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ---------------- PROTECTED ----------------
@router.get("/profile")
def profile(username: str = Depends(get_current_user)):
    return {"username": username, "message": "JWT auth successful"}
