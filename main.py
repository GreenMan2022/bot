import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from handlers import router
from utils.database import init_db, delete_old_rides

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

async def cleanup_worker():
    """Фоновая задача для очистки очень старых поездок (15+ минут после начала)"""
    # Интервал запуска проверки (секунд). По умолчанию — 60 секунд.
    INTERVAL_SECONDS = 60
    while True:
        try:
            logger.debug("Запуск очистки завершённых поездок (старше 15 минут)...")
            removed = await delete_old_rides()
            if removed:
                logger.info(f"cleanup_worker: удалено {removed} поездок.")
            await asyncio.sleep(INTERVAL_SECONDS)
        except Exception as e:
            logger.error(f"Ошибка в cleanup_worker: {e}")
            await asyncio.sleep(10)

async def set_commands(bot: Bot):
    """Установка команд бота - БЕЗ админских команд"""
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="offer", description="Предложить поездку"),
        BotCommand(command="search", description="Найти поездку"),
        BotCommand(command="mybookings", description="Мои бронирования"),
        BotCommand(command="profile", description="Мой профиль"),
        BotCommand(command="blacklist", description="Чёрный список (водители)"),
        BotCommand(command="settings", description="Настройки (водители)"),
        BotCommand(command="setup", description="Настройка профиля"),
        BotCommand(command="help", description="Помощь"),
    ]
    await bot.set_my_commands(commands)
    logger.info(f"Установлено {len(commands)} команд бота (без админских)")

async def main():
    logger.info("=" * 50)
    logger.info("ЗАПУСК БОТА CARPOOLBOT")
    logger.info("=" * 50)
    
    try:
        logger.info("Инициализация базы данных...")
        await init_db()
        logger.info("База данных инициализирована успешно")
        
        bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
        await set_commands(bot)
        
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        dp.include_router(router)
        
        logger.info("Все маршрутизаторы загружены")
        
        asyncio.create_task(cleanup_worker())
        logger.info("Фоновая задача очистки старых поездок запущена")
        
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Вебхук удален, обновления сброшены")
        
        logger.info("=" * 50)
        logger.info("Бот успешно запущен!")
        logger.info("Доступные фоновые задачи:")
        logger.info("1. Очистка поездок старше 7 дней (каждый час)")
        logger.info("=" * 50)
        logger.info("Для остановки нажмите Ctrl+C")
        logger.info("=" * 50)
        
        await dp.start_polling(bot)
        
    except KeyboardInterrupt:
        logger.info("\n" + "=" * 50)
        logger.info("Бот остановлен пользователем (Ctrl+C)")
        logger.info("=" * 50)
    except Exception as e:
        logger.error("\n" + "=" * 50)
        logger.error(f"КРИТИЧЕСКАЯ ОШИБКА: {e}", exc_info=True)
        logger.error("=" * 50)
        logger.info("Бот остановлен из-за ошибки")
    finally:
        logger.info("\n" + "=" * 50)
        logger.info("Завершение работы бота...")
        logger.info("=" * 50)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("Бот остановлен пользователем")
        print("=" * 50)
    except Exception as e:
        print("\n" + "=" * 50)
        print(f"Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        print("=" * 50)