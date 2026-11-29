import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from bot import config
from bot.handlers import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("bot")

async def main():
    if not config.BOT_TOKEN:
        logger.warning(
            "⚠️ ВНИМАНИЕ: Переменная BOT_TOKEN не задана в файле .env!\n"
            "Пожалуйста, укажите токен Telegram-бота в файле .env перед запуском."
        )

    # Инициализация бота и диспетчера с хранилищем состояний в памяти
    bot = Bot(
        token=config.BOT_TOKEN or "dummy_token_for_init",
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Регистрация обработчиков
    dp.include_router(router)

    logger.info("Бот для генерации презентаций запускается...")
    try:
        # Пропуск накопившихся апдейтов и запуск long polling
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен пользователем.")
