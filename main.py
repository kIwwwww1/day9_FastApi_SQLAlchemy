from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship, Session, declarative_base
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

engine = create_engine('postgresql://postgres:12345@localhost:5432/postgres')
app = FastAPI()

Base = declarative_base()

class CreateUser(BaseModel):
    name: str = Field(max_length=20)
    age: int = Field(gt=14)

class CreatePost(BaseModel):
    ...
    

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String(20), nullable=False)
    age = Column(Integer, nullable=True)

    posts = relationship('Post', back_populates='user')

class Post(Base):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    title = Column(String(50), nullable=False)
    description = Column(String(250), nullable=False)
    
    user = relationship('User', back_populates='posts')

Base.metadata.create_all(engine)

@app.get('/users')
def get_users_profile():
    with Session(engine) as session:
        users = session.query(User).all()
        return users

@app.post('/create_user')
def create_user(new_user: CreateUser):
    try:
        with Session(engine) as session:
            session.add(User(name=new_user.name, age=new_user.age))
            session.commit()
            return {'Ok': 'Пользователь добавлен'}
    except Exception:
        raise HTTPException(status_code=404, detail='Пользователь не добавлен')
        

@app.put('/create_user/update/{user_id}')
def update_user(user_id: int, new_user_data: CreateUser):
    try:
        with Session(engine) as session:
            user_for_update = session.query(User).filter_by(id=user_id).first()
            user_for_update.name, user_for_update.age = new_user_data.name, new_user_data.age
            session.commit()
            return {'Ok': 'Пользователь обновлен'}
    except Exception:
        raise HTTPException(status_code=404, detail='Пользователь не обновлен')
    
@app.delete('/users/delete_user/{user_id}')
def delete_user(user_id: int):
    try:
        with Session(engine) as session:
            session.query(User).filter_by(id=user_id).delete()
            session.commit()
            return {'Ok': 'Пользователь удален'}
    except Exception:
        raise HTTPException(status_code=404, detail='Пользователь не удален')
