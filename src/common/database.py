from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from loguru import logger


Base = declarative_base()

class Database:
    def __init__(self):
        password = os.environ.get('DB_PASSWORD')
        host = "deepseek"
        port = "13306"
        user = "root"
        database = "ai_wisdom"
        self.connection_string = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
        self.engine = create_engine(self.connection_string)
        self.Session = sessionmaker(bind=self.engine)
        logger.info(f"Database session with {database} created")
    
    def get_session(self):
        return self.Session()
    
    def create_all(self):
        Base.metadata.create_all(self.engine)