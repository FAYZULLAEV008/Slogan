from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_style_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора стиля презентации с кнопками Назад и Отмена"""
    keyboard = [
        [
            InlineKeyboardButton(text="🎓 Академический", callback_data="style:academic"),
            InlineKeyboardButton(text="⚡ Технологичный", callback_data="style:tech"),
        ],
        [
            InlineKeyboardButton(text="✨ Минималистичный", callback_data="style:minimal"),
        ],
        [
            InlineKeyboardButton(text="⬅️ Назад", callback_data="action:back_to_topic"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="action:cancel"),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура с кнопкой отмены"""
    keyboard = [
        [
            InlineKeyboardButton(text="❌ Отмена", callback_data="action:cancel")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_retry_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура при возникновении ошибки генерации или отправки"""
    keyboard = [
        [
            InlineKeyboardButton(text="🔄 Повторить попытку", callback_data="action:retry"),
        ],
        [
            InlineKeyboardButton(text="✏️ Ввести другую тему", callback_data="action:back_to_topic"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="action:cancel"),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
