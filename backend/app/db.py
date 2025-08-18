from sqlmodel import SQLModel, create_engine, Session
import os
DB_FILE = os.getenv('SMARTRECYCLE_DB', 'storage/smartrecycle.db')
os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
engine = create_engine(f"sqlite:///{DB_FILE}", echo=False, connect_args={'check_same_thread': False})
def init_db():
    SQLModel.metadata.create_all(engine)
def get_session():
    return Session(engine)
