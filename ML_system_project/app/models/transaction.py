from models.base import BaseEntity
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.transaction import Transaction



class Transaction(BaseEntity):
    
    "Класс транзакций"
    
    def __init__(self, user_id, amount):
        super().__init__()
        self.user_id = user_id
        self.amount = amount
        self.transaction_id = self._id