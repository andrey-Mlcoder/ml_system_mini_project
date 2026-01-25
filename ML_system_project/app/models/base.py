from datetime import datetime



class BaseEntity:
    
    """Базовый класс для присвоения уникального id
    и времени создания аккаунтов, задач и т.д."""
    
    def __init__(self):
        self._id = id(self)
        self._created = datetime.now()