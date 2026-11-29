from aiogram.fsm.state import State, StatesGroup

class PresentationFSM(StatesGroup):
    entering_topic = State()   # Ввод темы презентации
    choosing_style = State()   # Выбор визуального стиля оформления
    generating = State()       # Генерация и отправка (блокировка повторных нажатий)
    failed = State()           # Состояние ошибки с возможностью повторной попытки
