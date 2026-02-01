from models.user import User
from datetime import datetime
from models.transaction import Transaction
from models.admin import Admin
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from typing import List, Optional

def get_all_transactions(session: Session) -> List[Transaction]:
    
    try:
        statement = select(Transaction)
        transactions = session.exec(statement).all()
        return transactions
    except Exception as e:
        raise

def make_decision(request: dict, session: Session) -> dict:

    amount = request.get("amount", 0)
    if amount > 0:
        return {"status": "approved", "message": "Запрос одобрен"}
    else:
        return {"status": "denied", "message": "Запрос отклонен"}
    
def add_to_history(admin_id: int, user_id: int, amount: float, session: Session):
    admin = session.query(Admin).filter(Admin.admin_id == admin_id).first()
    if admin:
        admin.add_to_history(user_id, amount, f"Добавление баланса через админа {admin_id}")
        session.commit()
        
def add_balance_to_user(admin_id: int, user_id: int, amount: float, session: Session) -> Optional[User]:
    
    user = session.query(User).filter(User.user_id == user_id).first()
    if user:
            user.balance.amount += amount
            session.commit()
            session.refresh(user)
            add_to_history(admin_id, user_id, amount, session)
            return user
    return None
