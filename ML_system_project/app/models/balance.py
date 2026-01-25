from models.base import BaseEntity
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.transaction import Transaction



class Balance(BaseEntity):

    "Класс баланс пользователя"

    def __init__(self, initial_balance=0):
        super().__init__()
        self.amount = initial_balance
        self.history = []

    def deposit(self, amount):
        self.amount += amount
        self.history.append(Transaction(self._id, amount))

    def spend(self, amount):
        if self.amount >= amount:
            self.amount -= amount
            self.history.append(Transaction(self._id, -amount))
            return True
        return False