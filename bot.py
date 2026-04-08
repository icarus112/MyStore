import asyncio
from aiogram import Bot, Dispatcher, Router
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.types import Message
from aiogram.filters import CommandStart

from conf import TOKEN, BOT_PROXY
import logging

router = Router()

@router.message(CommandStart)
async def health_check(message: Message):
    await message.answer("I'm alive")

async def main():
    if BOT_PROXY:
        session = AiohttpSession(proxy=BOT_PROXY)
        bot = Bot(token=TOKEN, session=session)
        print(f"Proxy enabled: {BOT_PROXY}")
    else:
        bot = Bot(token=TOKEN)
        print("Proxy disabled")
    dp=Dispatcher()
    logging.basicConfig(level=logging.DEBUG)
    #в папке handlers много отдельных файлов и поэтому собираются в router
    dp.include_router(router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("бот выкл.")