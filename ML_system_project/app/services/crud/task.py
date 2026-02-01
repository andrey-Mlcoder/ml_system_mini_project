from models.task import Task, TaskStatus
from models.user import User
from models.model import ML_model
from models.balance import Balance
from models.transaction import Transaction
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from typing import Optional

def get_task_by_id(task_id: int, session: Session) -> Optional[Task]:
 
    try:
        statement = select(Task).where(Task.task_id == task_id).options(
            selectinload(User.tasks))
        task = session.exec(statement).first()
        return task
    except Exception as e:
        raise

def get_user_by_task_id(task_id: int, user_id: int, session: Session) -> Optional[User]:
 
    try:
        task = session.query(Task).filter(Task.user_id == user_id).first()
        if task:
            user = task.user
        return user
    except Exception as e:
        raise

def execute(task_id: int, input_data: str, session: Session) -> dict:
    try:
        task = session.query(Task).filter(Task.task_id == task_id).first()
        if not task:
            return {"status": "failure", "message": "Задача не найдена"}

        if not task.validate_input(input_data):
            return {"status": "failure", "message": "Некорректные входные данные"}

        from services.crud.model import predict
        response = predict(task.model_id, input_data, session)
        
        if response["status"] == "success":
            task.status = TaskStatus.COMPLETED
            task.output_data = str(response.get("result", ""))
            session.commit()
            return {"status": "success", "result": response["result"]}
        else:
            task.status = TaskStatus.FAILED
            session.commit()
            return {"status": "failure", "message": "Ошибка предсказания"}

    except Exception as e:
        session.rollback()
        raise ValueError(f"Ошибка выполнения задачи: {str(e)}")
        
def create_task(user_id: int, model_id: int, input_data: str, cost: float, description: Optional[str], session: Session) -> Optional[Task]:
    """
    Создает задачу для пользователя, проверяет баланс и исполняет задание.
    """
    from services.crud.balance import spend 
    user = session.query(User).filter(User.user_id == user_id).first()
    model = session.query(ML_model).filter(ML_model.model_id == model_id).first()

    if not user:
        raise ValueError(f"Пользователь с ID {user_id} не найден")
    
    if not model:
        raise ValueError(f"Модель с ID {model_id} не найдена")

    if user.balance.amount < cost:
        return {"error": "Недостаточно средств на вашем балансе."}

    task = Task(
        user_id=user_id,
        model_id=model_id,
        input_data=input_data,
        cost=cost,
        description=description or f"Задача для модели {model.name}")

    try:
        session.add(task)
        session.flush()

        response = execute(task.task_id, input_data, session)

        if response["status"] == "success":
            spend(user.balance.balance_id, cost, session)
            transaction = Transaction(
                balance_id=user.balance.balance_id,
                amount=-cost)
            session.add(transaction)
        else:
            task.status = TaskStatus.FAILED
            return {"error": "Ошибка выполнения задачи"}

        session.commit()
        session.refresh(task)
        return task

    except Exception as e:
        session.rollback()
        raise ValueError(f"Ошибка при создании задачи: {str(e)}")