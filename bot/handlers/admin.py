import os
import aiohttp
import aiofiles
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import is_admin


router = Router()


class AdminStates(StatesGroup):
    """States for admin photo upload flow"""
    waiting_for_grid_size = State()
    waiting_for_new_name = State()
    waiting_for_new_size = State()


# Grid size options for inline keyboard
GRID_SIZES = [16, 32, 48, 64]


def get_grid_size_keyboard() -> InlineKeyboardMarkup:
    """Create inline keyboard for grid size selection"""
    buttons = []
    
    for size in GRID_SIZES:
        buttons.append([
            InlineKeyboardButton(
                text=f"{size}×{size} пикселей",
                callback_data=f"grid_size_{size}"
            )
        ])
    
    buttons.append([
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_upload")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Admin panel command"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет прав администратора.")
        return
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Список уровней", callback_data="admin_list_levels")],
        [InlineKeyboardButton(text="➕ Добавить уровень", callback_data="admin_add_level")],
        [InlineKeyboardButton(text="❌ Закрыть", callback_data="admin_close")]
    ])
    
    await message.answer(
        "🔧 <b>Админ-панель Pixel Art Game</b>\n\n"
        "Выберите действие:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.message(F.photo)
async def handle_photo(message: Message, state: FSMContext):
    """Handle photo upload from admin"""
    if not is_admin(message.from_user.id):
        return
    
    # Get the largest photo version
    photo = message.photo[-1]
    
    # Save photo file_id in state
    await state.update_data(
        photo_file_id=photo.file_id,
        caption=message.caption or None
    )
    
    # Ask for grid size
    await message.answer(
        "📐 <b>Выберите размер сетки:</b>\n\n"
        "Чем больше размер, тем детальнее будет изображение, "
        "но и сложнее для игрока.",
        reply_markup=get_grid_size_keyboard(),
        parse_mode="HTML"
    )
    
    await state.set_state(AdminStates.waiting_for_grid_size)


@router.callback_query(F.data.startswith("grid_size_"))
async def process_grid_size(callback: CallbackQuery, state: FSMContext):
    """Process grid size selection for new photo upload"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    # Check current state - if waiting_for_new_size, this is handled by resize_level_finish
    current_state = await state.get_state()
    if current_state == AdminStates.waiting_for_new_size:
        # This will be handled by resize_level_finish callback
        return
    
    # Extract grid size
    grid_size = int(callback.data.split("_")[2])
    
    await callback.answer()
    await callback.message.edit_text("⏳ Обрабатываю изображение...")
    
    # Get photo data from state
    data = await state.get_data()
    photo_file_id = data.get("photo_file_id")
    caption = data.get("caption")
    
    if not photo_file_id:
        await callback.message.edit_text("❌ Ошибка: фото не найдено")
        await state.clear()
        return
    
    # Download photo
    file = await callback.bot.get_file(photo_file_id)
    file_path = file.file_path
    
    # Download file bytes
    photo_bytes = await callback.bot.download_file(file_path)
    image_data = photo_bytes.read()
    
    # Send to backend for processing
    try:
        # Backend URL внутри Docker сети
        backend_url = "http://backend:8000"
        
        async with aiohttp.ClientSession() as session:
            # Prepare multipart form data
            form = aiohttp.FormData()
            form.add_field('image', image_data, filename='photo.jpg', content_type='image/jpeg')
            form.add_field('grid_size', str(grid_size))
            form.add_field('admin_id', str(callback.from_user.id))
            
            if caption:
                form.add_field('level_name', caption)
            
            # Send request
            async with session.post(
                f"{backend_url}/api/admin/generate-level",
                data=form
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    await callback.message.edit_text(
                        f"✅ <b>Уровень создан!</b>\n\n"
                        f"🆔 ID: <code>{result['image_id']}</code>\n"
                        f"📝 Название: {result['name']}\n"
                        f"📏 Размер: {result['width']}×{result['height']}\n"
                        f"🎨 Пикселей: {result['total_pixels']}\n"
                        f"🌈 Цветов: {result['num_colors']}\n"
                        f"⭐ Сложность: {result['difficulty']}\n\n"
                        f"Уровень доступен для игроков!",
                        parse_mode="HTML"
                    )
                elif response.status == 403:
                    await callback.message.edit_text("⛔ Ошибка: недостаточно прав")
                else:
                    error_data = await response.json()
                    await callback.message.edit_text(
                        f"❌ Ошибка обработки:\n{error_data.get('detail', 'Unknown error')}"
                    )
    
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")
    
    # Clear state
    await state.clear()


@router.callback_query(F.data == "cancel_upload")
async def cancel_upload(callback: CallbackQuery, state: FSMContext):
    """Cancel photo upload"""
    await callback.answer()
    await callback.message.edit_text("❌ Загрузка отменена")
    await state.clear()


@router.callback_query(F.data == "admin_list_levels")
async def list_levels(callback: CallbackQuery):
    """List all levels with edit buttons"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    await callback.answer()
    
    try:
        backend_url = "http://backend:8000"
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{backend_url}/api/admin/levels?admin_id={callback.from_user.id}"
            ) as response:
                if response.status == 200:
                    levels = await response.json()
                    
                    if not levels:
                        await callback.message.edit_text("📭 Нет доступных уровней")
                        return
                    
                    # Create buttons for each level
                    buttons = []
                    for level in levels:
                        buttons.append([
                            InlineKeyboardButton(
                                text=f"📝 {level['name']} ({level['width']}×{level['height']})",
                                callback_data=f"edit_level_{level['image_id']}"
                            )
                        ])
                    
                    buttons.append([
                        InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")
                    ])
                    
                    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
                    
                    await callback.message.edit_text(
                        "📋 <b>Выберите уровень для редактирования:</b>",
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.edit_text("❌ Ошибка загрузки списка")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")


@router.callback_query(F.data == "admin_add_level")
async def add_level(callback: CallbackQuery):
    """Prompt to add new level"""
    await callback.answer()
    await callback.message.edit_text(
        "📤 <b>Добавление нового уровня</b>\n\n"
        "Отправьте фото, чтобы создать новый уровень.\n"
        "Поддерживаемые форматы: JPEG, PNG\n\n"
        "Вы можете добавить подпись к фото - это будет название уровня.",
        parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery):
    """Go back to main admin menu"""
    await callback.answer()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Список уровней", callback_data="admin_list_levels")],
        [InlineKeyboardButton(text="➕ Добавить уровень", callback_data="admin_add_level")],
        [InlineKeyboardButton(text="❌ Закрыть", callback_data="admin_close")]
    ])
    
    await callback.message.edit_text(
        "🔧 <b>Админ-панель Pixel Art Game</b>\n\n"
        "Выберите действие:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("edit_level_"))
async def edit_level_menu(callback: CallbackQuery):
    """Show edit menu for specific level"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    level_id = callback.data.replace("edit_level_", "")
    await callback.answer()
    
    try:
        backend_url = "http://backend:8000"
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{backend_url}/api/admin/levels?admin_id={callback.from_user.id}"
            ) as response:
                if response.status == 200:
                    levels = await response.json()
                    level = next((l for l in levels if l['image_id'] == level_id), None)
                    
                    if not level:
                        await callback.message.edit_text("❌ Уровень не найден")
                        return
                    
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(
                            text="✏️ Изменить название",
                            callback_data=f"rename_level_{level_id}"
                        )],
                        [InlineKeyboardButton(
                            text="📐 Изменить размер холста",
                            callback_data=f"resize_level_{level_id}"
                        )],
                        [InlineKeyboardButton(
                            text="🗑️ Удалить уровень",
                            callback_data=f"delete_level_{level_id}"
                        )],
                        [InlineKeyboardButton(
                            text="🔙 Назад к списку",
                            callback_data="admin_list_levels"
                        )]
                    ])
                    
                    await callback.message.edit_text(
                        f"🎨 <b>Редактирование уровня</b>\n\n"
                        f"🆔 ID: <code>{level['image_id']}</code>\n"
                        f"📝 Название: {level['name']}\n"
                        f"📏 Размер: {level['width']}×{level['height']}\n"
                        f"🎯 Пикселей: {level['total_pixels']}\n"
                        f"⭐ Сложность: {level['difficulty']}\n\n"
                        f"Выберите действие:",
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.edit_text("❌ Ошибка загрузки данных")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")


@router.callback_query(F.data.startswith("rename_level_"))
async def rename_level_start(callback: CallbackQuery, state: FSMContext):
    """Start rename flow"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    level_id = callback.data.replace("rename_level_", "")
    await state.update_data(level_id=level_id)
    await state.set_state(AdminStates.waiting_for_new_name)
    
    await callback.answer()
    await callback.message.edit_text(
        "✏️ <b>Изменение названия</b>\n\n"
        "Отправьте новое название для уровня:",
        parse_mode="HTML"
    )


@router.message(AdminStates.waiting_for_new_name)
async def rename_level_finish(message: Message, state: FSMContext):
    """Finish rename flow"""
    if not is_admin(message.from_user.id):
        return
    
    data = await state.get_data()
    level_id = data.get("level_id")
    new_name = message.text.strip()
    
    if not new_name:
        await message.answer("❌ Название не может быть пустым")
        return
    
    try:
        backend_url = "http://backend:8000"
        async with aiohttp.ClientSession() as session:
            form = aiohttp.FormData()
            form.add_field('admin_id', str(message.from_user.id))
            form.add_field('name', new_name)
            
            async with session.put(
                f"{backend_url}/api/admin/levels/{level_id}",
                data=form
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    await message.answer(
                        f"✅ Название изменено!\n\n"
                        f"🆔 ID: <code>{result['image_id']}</code>\n"
                        f"📝 Новое название: {result['name']}",
                        parse_mode="HTML"
                    )
                else:
                    error = await response.json()
                    await message.answer(f"❌ Ошибка: {error.get('detail', 'Unknown error')}")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}")
    
    await state.clear()


@router.callback_query(F.data.startswith("resize_level_"))
async def resize_level_start(callback: CallbackQuery, state: FSMContext):
    """Start resize flow"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    level_id = callback.data.replace("resize_level_", "")
    await state.update_data(level_id=level_id)
    
    await callback.answer()
    await callback.message.edit_text(
        "📐 <b>Изменение размера холста</b>\n\n"
        "⚠️ <b>Внимание!</b> Изменение размера холста пересоздаст сетку пикселей.\n"
        "Все текущие данные уровня будут потеряны!\n\n"
        "Выберите новый размер:",
        reply_markup=get_grid_size_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AdminStates.waiting_for_new_size)


@router.callback_query(AdminStates.waiting_for_new_size, F.data.startswith("grid_size_"))
async def resize_level_finish(callback: CallbackQuery, state: FSMContext):
    """Finish resize flow"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    grid_size = int(callback.data.split("_")[2])
    data = await state.get_data()
    level_id = data.get("level_id")
    
    await callback.answer()
    await callback.message.edit_text("⏳ Изменяю размер холста...")
    
    try:
        backend_url = "http://backend:8000"
        async with aiohttp.ClientSession() as session:
            form = aiohttp.FormData()
            form.add_field('admin_id', str(callback.from_user.id))
            form.add_field('new_size', str(grid_size))
            
            async with session.put(
                f"{backend_url}/api/admin/levels/{level_id}/resize",
                data=form
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    await callback.message.edit_text(
                        f"✅ Размер холста изменён!\n\n"
                        f"🆔 ID: <code>{result['image_id']}</code>\n"
                        f"📝 Название: {result['name']}\n"
                        f"📏 Новый размер: {result['width']}×{result['height']}\n"
                        f"🎯 Пикселей: {result['total_pixels']}",
                        parse_mode="HTML"
                    )
                else:
                    error = await response.json()
                    await callback.message.edit_text(
                        f"❌ Ошибка: {error.get('detail', 'Unknown error')}"
                    )
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")
    
    await state.clear()


@router.callback_query(AdminStates.waiting_for_new_size, F.data == "cancel_upload")
async def cancel_resize(callback: CallbackQuery, state: FSMContext):
    """Cancel resize"""
    await callback.answer()
    await callback.message.edit_text("❌ Изменение размера отменено")
    await state.clear()


@router.callback_query(F.data.startswith("delete_level_"))
async def delete_level_confirm(callback: CallbackQuery):
    """Show delete confirmation"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    level_id = callback.data.replace("delete_level_", "")
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="✅ Да, удалить",
            callback_data=f"confirm_delete_{level_id}"
        )],
        [InlineKeyboardButton(
            text="❌ Отмена",
            callback_data=f"edit_level_{level_id}"
        )]
    ])
    
    await callback.answer()
    await callback.message.edit_text(
        "🗑️ <b>Удаление уровня</b>\n\n"
        "⚠️ Вы уверены, что хотите удалить этот уровень?\n"
        "Это действие нельзя отменить!",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("confirm_delete_"))
async def delete_level_execute(callback: CallbackQuery):
    """Execute level deletion"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Недостаточно прав", show_alert=True)
        return
    
    level_id = callback.data.replace("confirm_delete_", "")
    
    await callback.answer()
    await callback.message.edit_text("⏳ Удаляю уровень...")
    
    try:
        backend_url = "http://backend:8000"
        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"{backend_url}/api/admin/levels/{level_id}?admin_id={callback.from_user.id}"
            ) as response:
                if response.status == 200:
                    await callback.message.edit_text(
                        f"✅ Уровень <code>{level_id}</code> успешно удалён!",
                        parse_mode="HTML"
                    )
                else:
                    error = await response.json()
                    await callback.message.edit_text(
                        f"❌ Ошибка: {error.get('detail', 'Unknown error')}"
                    )
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")


@router.callback_query(F.data == "admin_close")
async def close_admin(callback: CallbackQuery):
    """Close admin panel"""
    await callback.answer()
    await callback.message.delete()
