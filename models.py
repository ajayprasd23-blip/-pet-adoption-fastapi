from pydantic import BaseModel
from pydantic import BaseModel, ConfigDict

class PetCreate(BaseModel):
    name: str
    species: str
    breed: str
    age: int
    gender: str
    description: str
    adoption_status: str = "Available"

from typing import Optional

class PetUpdate(BaseModel):
    name: Optional[str] = None
    species: Optional[str] = None
    breed: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    description: Optional[str] = None
    adoption_status: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str