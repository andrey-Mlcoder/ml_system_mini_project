import enum
from models.base import BaseEntity
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.model import ML_model



class TaskStatus(enum.Enum):

    "Класс для отображения статуса задачи"
    
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Task(BaseEntity):

    "Задача для предсказания модели"
    
    valid_images = {'Словарь с валидными данными'}

    def __init__(self, description, model, cost):
        super().__init__()
        self.description = description
        self.model = model
        self.cost = cost
        self.status = TaskStatus.PROCESSING.value
        self.task_id = self._id
        
    def validate_input(self, input_data):
        #Проверяем входные данные
        if input_data in valid_images.keys():
            return True
        return False
        
    def execute(self, input_data):
        #Передаем данные в модель
        if self.validate_input(input_data):
            #Получение ответа от модели
            response = self.model.predict(input_data)
            if response["status"] == "success":
                self.status = TaskStatus.COMPLETED.value
            else:
                self.status = TaskStatus.FAILED.value
                return {"status": "failure", "message": "Ошибка предсказания"}
        else:
            return {"status": "failure", "message": "Некорректные входные данные"}
        return response