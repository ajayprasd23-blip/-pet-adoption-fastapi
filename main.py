from fastapi import FastAPI, Depends, status, HTTPException
from sqlalchemy.orm import Session

from database import engine, Base, get_db
import database_models
#from models import PetCreate,PetUpdate
from sqlalchemy import or_
from models import PetCreate, PetUpdate, UserCreate, UserResponse
from security import hash_password
from fastapi.security import OAuth2PasswordRequestForm
from models import TokenResponse
from security import verify_password, create_access_token
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from security import decode_access_token

Base.metadata.create_all(bind=engine)

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login/")

@app.post("/pets/", status_code=status.HTTP_201_CREATED)
def add_pet(pet: PetCreate, db: Session = Depends(get_db)):

    db_pet = database_models.Pet(**pet.model_dump())

    db.add(db_pet)
    db.commit()
    db.refresh(db_pet)

    return db_pet

@app.get("/pets/")
def get_all_pets(db: Session = Depends(get_db)):

    pets = db.query(database_models.Pet).all()

    return pets

@app.get("/pets/search/")
def search_pets(keyword: str, db: Session = Depends(get_db)):

    pets = db.query(database_models.Pet).filter(
        or_(
            database_models.Pet.name.ilike(f"%{keyword}%"),
            database_models.Pet.breed.ilike(f"%{keyword}%")
        )
    ).all()

    return pets


@app.get("/pets/{pet_id}")
def get_pet_by_id(pet_id: int, db: Session = Depends(get_db)):

    pet = db.query(database_models.Pet).filter(
        database_models.Pet.id == pet_id
    ).first()

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    return pet

@app.put("/pets/{pet_id}")
def update_pet(
    pet_id: int,
    pet: PetCreate,
    db: Session = Depends(get_db)
):
    db_pet = db.query(database_models.Pet).filter(
        database_models.Pet.id == pet_id
    ).first()

    if db_pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    for key, value in pet.model_dump().items():
        setattr(db_pet, key, value)

    db.commit()
    db.refresh(db_pet)

    return db_pet

@app.patch("/pets/{pet_id}")
def update_pet_partially(
    pet_id: int,
    pet: PetUpdate,
    db: Session = Depends(get_db)
):
    db_pet = db.query(database_models.Pet).filter(
        database_models.Pet.id == pet_id
    ).first()

    if db_pet is None:
        return {"message": "Pet not found"}

    update_data = pet.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_pet, key, value)

    db.commit()
    db.refresh(db_pet)

    return db_pet

@app.delete("/pets/{pet_id}")
def delete_pet(pet_id: int, db: Session = Depends(get_db)):

    pet = db.query(database_models.Pet).filter(
        database_models.Pet.id == pet_id
    ).first()

    if pet is None:
        raise HTTPException(
            status_code=404,
            detail="Pet not found"
        )

    db.delete(pet)
    db.commit()

    return {"message": "Pet deleted successfully"}


@app.get("/pets/species/{species}")
def get_pets_by_species(species: str, db: Session = Depends(get_db)):

    pets = db.query(database_models.Pet).filter(
        database_models.Pet.species == species
    ).all()

    return pets

@app.get("/pets/status/{status}")
def get_pets_by_status(status: str, db: Session = Depends(get_db)):

    pets = db.query(database_models.Pet).filter(
        database_models.Pet.adoption_status == status
    ).all()

    return pets

@app.post("/register/", response_model=UserResponse)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(database_models.Users).filter(
        database_models.Users.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    db_user = database_models.Users(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user

@app.post("/login/", response_model=TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(database_models.Users).filter(
        database_models.Users.username == form_data.username
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token(
        data={"sub": user.username}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = decode_access_token(token)

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = db.query(database_models.Users).filter(
        database_models.Users.username == username
    ).first()

    if user is None:
        raise credentials_exception

    return user

@app.get("/profile/", response_model=UserResponse)
def get_profile(
    current_user: database_models.Users = Depends(get_current_user)
):
    return current_user