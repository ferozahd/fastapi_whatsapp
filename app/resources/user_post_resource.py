from pydantic import BaseModel

class UserPostResource(BaseModel):
    username: str
    password: str

class UserLoginPostResource(BaseModel):
    username: str
    password: str
