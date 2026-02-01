from models.balance import Balance
from models.transaction import Transaction
from sqlmodel import Session, select
from typing import List, Optional

def get_balance_by_user_id(user_id: int, session: Session) -> Optional[Balance]:
    
    try:
        statement = select(Balance).where(Balance.user_id == user_id)
        balance = session.exec(statement).first()
        return balance
    except Exception as e:
        raise

def get_transactions_by_balance_id(balance_id: int, session: Session) -> List[Transaction]:
    
    transaction_history = session.query(Transaction).filter(Transaction.balance_id == balance_id).all()
    return transaction_history

def spend(balance_id: int, amount: float, session: Session) -> Optional[Balance]:
   
    balance = session.query(Balance).filter(Balance.balance_id == balance_id).first()
    if balance and balance.amount >= amount:
        balance.amount -= amount
        session.commit()
        return balance
    return None

def deposit(balance_id: int, amount: float, session: Session) -> Optional[Balance]:
   
    balance = session.query(Balance).filter(Balance.balance_id == balance_id).first()
    if balance:
        balance.amount += amount
        session.commit()
        return balance
    return None