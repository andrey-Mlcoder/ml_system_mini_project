from sqlmodel import SQLModel, Session, create_engine 
from contextlib import contextmanager
from .config import get_settings
from models.user import User
from models.balance import Balance
from models.model import ML_model
from models.admin import Admin
from models.transaction import Transaction
from models.task import Task, TaskStatus

def get_database_engine():
    """
    Create and configure the SQLAlchemy engine.
    
    Returns:
        Engine: Configured SQLAlchemy engine
    """
    settings = get_settings()
    
    engine = create_engine(
        url=settings.DATABASE_URL_psycopg,
        echo=settings.DEBUG,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=3600
    )
    return engine

engine = get_database_engine()

def get_session():
    with Session(engine) as session:
        yield session
        
def init_db(drop_all: bool = False) -> None:
    
    try:
        engine = get_database_engine()
        if drop_all:
            SQLModel.metadata.drop_all(engine)
        
        SQLModel.metadata.create_all(engine)
        with Session(engine) as session:
            
            print("\nСоздание демо-пользователей...")

            demo_balance = Balance(amount=1000.0)
            demo_balance_2 = Balance(amount=3000.0)
            demo_balance_3 = Balance(amount=5000.0)
            
            demo_user = User(
                    username="demo_user",
                    email="demo@example.com",
                    password="demo123",
                    balance=demo_balance)
            
            demo_user_2 = User(
                    username="demo_user_2",
                    email="demo2@example.com",
                    password="demo456",
                    balance=demo_balance_2)

            demo_user_3 = User(
                    username="demo_user_3",
                    email="demo3@example.com",
                    password="demo789",
                    balance=demo_balance_3)
            
            session.add(demo_user)
            session.add(demo_user_2) 
            session.add(demo_user_3)
            
            print("Созданы демо-пользователи с балансом!")
            
            print("Создание ML моделей...")
            
            ocr_russian = ML_model(
                    name="OCR Russian",
                    model_type="ocr",
                    description="Модель для распознавания русского текста",
                    version="1.0.0")
            ocr_russian.set_languages(["ru"])
            session.add(ocr_russian)
            
            ocr_english = ML_model(
                    name="OCR English",
                    model_type="ocr",
                    description="Модель для распознавания английского текста",
                    version="1.0.0")
            ocr_english.set_languages(["en"])
            session.add(ocr_english)
            print("ML модели созданы!")

            print("Добавление админов...")
            
            super_admin = Admin(
                    username="super_admin",
                    history="{}")

            super_admin_2 = Admin(
                    username="super_admin_2",
                    history="{}")

            session.add(super_admin)
            session.add(super_admin_2)

            print("Создание тестовых задач...")

            session.flush()
            demo_user = session.query(User).filter(User.username == "demo_user").first()
            demo_user_2 = session.query(User).filter(User.username == "demo_user_2").first()
            ocr_russian_model = session.query(ML_model).filter(ML_model.name == "OCR Russian").first()
            ocr_english_model = session.query(ML_model).filter(ML_model.name == "OCR English").first()

            task1 = Task(user_id=demo_user.user_id,
                        model_id=ocr_russian_model.model_id,
                        input_data="key1",
                        cost=10.0,
                        description="Распознавание русского текста на изображении",
                        output_data="Распознанный текст: Привет, мир!",
                        status=TaskStatus.COMPLETED)
            session.add(task1)

            task2 = Task(user_id=demo_user_2.user_id,
                        model_id=ocr_english_model.model_id,
                        input_data="key2",
                        cost=15.0,
                        description="Распознавание английского текста на документе",
                        output_data="Recognized text: Hello, world!",
                        status=TaskStatus.COMPLETED)
            session.add(task2)

            session.commit()
            
    except Exception as e:
        raise

