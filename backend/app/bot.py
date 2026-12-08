import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from .config import settings

async def main():
    if not settings.bot_token:
        raise RuntimeError("Set BOT_TOKEN in .env before starting the bot")
    bot = Bot(settings.bot_token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message):
        keyboard = None
        if settings.webapp_url:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="Open Gather", web_app=WebAppInfo(url=settings.webapp_url))
            ]])
        await message.answer(
            "Welcome to Gather! Find activities, meet people and host your own events in Gomel.",
            reply_markup=keyboard
        )
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
