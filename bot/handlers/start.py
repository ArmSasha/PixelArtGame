from aiogram import Router
from aiogram.types import Message, WebAppInfo
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import WEB_APP_URL


router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command - show Mini App button"""
    
    # Create Mini App button
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎨 Открыть игру",
                    web_app=WebAppInfo(url=WEB_APP_URL)
                )
            ]
        ]
    )
    
    await message.answer(
        "🎨 <b>Pixel Art - Раскраска по номерам</b>\n\n"
        "Добро пожаловать в игру!\n\n"
        "🖼 Выбирайте уровни\n"
        "🎨 Раскрашивайте пиксели по номерам\n"
        "✨ Создавайте шедевры!\n\n"
        "Нажмите кнопку ниже, чтобы начать:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
