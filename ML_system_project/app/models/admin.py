from models.base import BaseEntity
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.user import User



class Admin(BaseEntity):
    
    "Класс Администратор"
    
   def __init__(self, username):
        super().__init__()
        self.username = username
        # История пополнений баланса
        self._history = {}
        self._admin_id = self._id
    
    def show_history(self):
        return self._history

    def make_decision(self, request):
        amount = request.get("amount", 0)
        # Модерация пополнения баланса от пользователя
        if amount > 0:
            return {"status": "approved", "message": "Запрос одобрен"}
        else:
            return {"status": "denied", "message": "Запрос отклонен"}
    
    def add_to_history(self, user_id, amount):
        # Добавляем запись в историю пополнений
        if user_id not in self._history:
            self._history[user_id] = []
        self._history[user_id].append(amount)

    def add_balance_to_user(self, user_id, amount):
        # Пополнение баланса пользователя администратором
        result = user.add_balance(amount, self)
        if result["status"] == "success":
            self.add_to_history(user_id, amount)
        return result

     def view_all_transactions(self):
        # Просмотр всех транзакций всех пользователей