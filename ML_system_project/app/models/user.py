from models.base import BaseEntity
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from models.balance import Balance
    from models.admin import Admin
    from models.task import Task



class User(BaseEntity):

    "Класс Пользователя"

    #Словарь для зарегестрированных пользователей
    _registered_users = {}

    def __init__(self, username: str, email: str, password: str):
        super().__init__()
        self.user_id = self._id 
        self.username = username
        self.email = email
        self.password = password
        self.balance = Balance()
        self._history = []

    def registration_user(self):
        #Регистрация пользователя
         User._registered_users[self.email] = self

    def autorisation_user(self, email, password):
        #Авторизация пользователя
        if email not in User._registered_users:
            print("Пользователь не найден")
            return None
        if user.password == password:
            return user
        else:
            print("Неверный пароль")
            return None  

    def get_info(self):
        #Просмотр информации о пользователе, в том числе о балансе
        return f"""username: {self.username}
                    email: {self.email}
                    balance: {self.balance.amount}"""

    def add_balance(self, amount, admin):
        #Пополнение баланса через модерацию админом
        decision = admin.make_decision({"amount": amount})
        if decision["status"] == "approved":
            self.balance.deposit(amount)
            return {"status": "success", "message": "Пополнение одобрено и проведено"}
        else:
            return {"status": "denied", "message": "Пополнение отклонено"}
            
    def create_task(self, description, model, cost, input_data):
        #Создание задачи для модели
        if self.balance.amount <= 0:
            return {"error": "Отсутствуют средства на вашем балансе."}
        task = Task(description, model, cost)
        response = task.execute(input_data)
        if response["status"] == "success":
            if self.balance.spend(cost):
                event = {
                    "timestamp": datetime.now(),
                    "description": description,
                    "input_data": input_data,
                    "result": response["result"],
                    "cost": cost}
                self._history.append(event)
                return {"result": response["result"],
                        "credit_cost": cost}
            else:
                return {"error": "Недостаточно средств на счёте"}
        else:
            return {"error": "Ошибка выполнения задачи"}

    def show_history(self):
        return self._history[:]