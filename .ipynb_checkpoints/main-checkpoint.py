from datetime import datetime


class BaseEntity:
    
    """Базовый класс для присвоения уникального id
    и времени создания аккаунтов, задач и т.д."""
    
    def __init__(self):
        self._id = id(self)
        self._created = datetime.now()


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
        self.balance = 0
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
                    balance: {self.balance}"""

    def add_balance(self, amount, admin):
        #Пополнение баланса через модерацию админом
        decision = admin.make_decision({"amount": amount})
        if decision["status"] == "approved":
            self.balance += amount
            transaction = Transaction(self.user_id, amount)
            self._history.append(("balance_added", transaction))
            return {"status": "success", "message": "Пополнение одобрено и проведено"}
        else:
            return {"status": "denied", "message": "Пополнение отклонено"}
            
    def create_task(self, description, model, cost, input_data):
        #Создание задачи для модели
        if self.balance >= cost:
            task = Task(description, model, cost)
            response = task.execute(input_data)
            if response["status"] == "success":
                transaction = Transaction(self.user_id, cost)
                self._history.append((task, transaction))
                self.balance -= cost
                return {"result": response["result"], "credit_cost": cost}
            else:
                return {"error": "Ошибка выполнения задачи"}
        else:
            return {"error": "Недостаточно средств на счёте"}

    def show_history(self):
        return self._history[:]


class Transaction(BaseEntity):
    
    "Класс транзакций"
    
    def __init__(self, user_id, amount):
        super().__init__()
        self.user_id = user_id
        self.amount = amount
        self.transaction_id = self._id


class Task(BaseEntity):

    "Задача для предсказания модели"
    
    valid_images = {'Словарь с валидными данными'}

    def __init__(self, description, model, cost):
        super().__init__()
        self.description = description
        self.model = model
        self.cost = cost
        self.status = 'processing'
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
                self.status = "completed"
        else:
           return {"status": "failure", "message": "Некорректные входные данные"}
        return response


class ML_model:

    "ML-модель для обработки данных"

    def __init__(self, name, version):
        self.name = name
        self.version = version

    def predict(self, input_data):
        #Предсказание модели...
        return {"status": "success", "result": f"model_predict for {input_data}"}


class Admin(BaseEntity):
    
    "Класс Администратор"
    
   def __init__(self, username):
        super().__init__()
        self.username = username
        # История пополнений баланса
        self._history = {}
        self._admin_id = self._id
    
    def show_history(self):
        return self._history_add_balance

    def make_decision(self, request):
        amount = request.get("amount", 0)
        # Модерация пополнения баланса от пользователя
        if amount > 0:
            return {"status": "approved", "message": "Запрос одобрен"}
        else:
            return {"status": "denied", "message": "Запрос отклонен"}
    
    def add_to_history(self, user_id, amount):
        # Добавляем запись в историю пополнений
        if user_id not in self._history_add_balance:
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