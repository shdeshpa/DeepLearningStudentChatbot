from contextlib import contextmanager

class BaseRepository:
    def __init__(self, database):
        self.database = database
    
    @contextmanager
    def session_scope(self):
        session = self.database.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def add(self, obj):
        with self.session_scope() as session:
            session.add(obj)
            session.flush()
            return obj

    def delete(self, obj):
        with self.session_scope() as session:
            session.delete(obj)
            session.flush()
            return obj
            

    def update(self, obj):
        with self.session_scope() as session:
            session.update(obj)
            session.flush()
            return obj
            
