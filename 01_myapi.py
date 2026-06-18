from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine,Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional,List

app=FastAPI(title="Integration with SQL ")

#Database setup
engine = create_engine("sqlite:///users.db", connect_args={"check_same_thread": False}) #create engine
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) #create session and bind it to engine
Base = declarative_base() #create base class for models

#Database Model
class User(Base):
    __tablename__="users"

    id = Column(Integer , primary_key=True , index=True)
    name=Column(String,nullable=False)
    email=Column(String,nullable=False,unique=True)
    role=Column(String,nullable=False)

Base.metadata.create_all(engine)



#Pydantic Models (Dataclass) for data validation and parsing
class UserCreate(BaseModel):
    name:str 
    email:str
    role:str

class UserResponse(BaseModel):
    id:int 
    name:str 
    email:str
    role:str

    class Config:
        from_attributes = True


def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

get_db()


#routes / Endpoints
@app.get("/")
def root():
    return {"message" : 
    "Learning FastAPI with SQL"
    }

#fetching user if it exist
@app.get("/users/{user_id}",response_model=UserResponse)
def get_user(user_id:int , db : Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code = 404, detail="User not found!")
    return user 

#filling users , Rule : name can be same of diff users , email shouldnt be same 
@app.post("/users/",response_model=UserResponse)
def create_user(user:UserCreate , db : Session =Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=409 , detail="User already exist")
    
    #create a new user
    new_user = User(**user.dict()) #new_user=an object of the User class
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


#update
@app.put("/users/{user_id}",response_model=UserResponse)
def update_user(user_id:int , user:UserCreate , db:Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code = 404 , detail="User doesn't exist!")
    
    for field,value in user.dict().items():
        setattr(db_user, field,value)

    db.commit()
    db.refresh(db_user)
    return db_user

#delete User
@app.delete("/users/{user_id}")
def delete_user(user_id: int  , db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code = 404 , detail="User doesn't exist!")
    
    db.delete(db_user)
    db.commit()
    return {"message":"user deleted"}

#get all uses
@app.get("/users/",response_model=List[UserResponse])
def get_all_users(db:Session = Depends(get_db)):
    return db.query(User).all()