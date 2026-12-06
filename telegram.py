import logging
# Настройка логирования 
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s | %(filename)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("telegram_logging.log", "w", encoding="utf-8")
    ]
)

logger = logging.getLogger(__name__)

# Импорт компонентов aiogram 
from aiogram.fsm.context import FSMContext
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, KeyboardButton, CallbackQuery
from aiogram.utils.keyboard import ReplyKeyboardBuilder
import asyncio

# Импорт собственных модулей 
from commands import bot_commands_list, START_COMMAND, HELP_COMMAND, FILMS_COMMAND, FAVORITES_COMMAND
from data import get_films
from keyboards import (
    create_keyboard_inline, 
    fav_button, 
    create_fav_folder_keyboard, 
    create_genres_keyboard, 
    create_films_by_genre_keyboard
)

# Токен бота 
TOKEN = ("")

# Создание диспетчера 
dp = Dispatcher()

# Словарь для хранения избранных фильмов каждого пользователя
favorites = {}

@dp.message(START_COMMAND)
async def start_command_func(message: Message):
    await message.answer(f"Hello, \"{message.from_user.username}\"") # , reply_markup

@dp.message(HELP_COMMAND)
async def help_command(message: Message):
    await message.answer("help command")

@dp.message(FILMS_COMMAND)
async def cmd_films(message: Message):
    await message.answer("Оберіть фільм зі списку:", reply_markup=create_keyboard_inline())

# Показываем описание выбранного фильма 
@dp.callback_query(F.data.startswith("film_"))
async def callback_handler(callback: CallbackQuery):
    film_name = callback.data.replace("film_", "", 1)
    data = get_films()
    for film in data:
        if film["name"].lower() == film_name.lower():
            text = (
                f" <b>{film.get('name')}</b>\n"
                f" Рейтинг: {film.get('rating', 'Немає')}\n"
                f" Жанр: {film.get('genre', 'Немає')}\n"
                f" Опис: {film.get('description', 'Немає')}"
            )
            await callback.message.answer(text, reply_markup=fav_button(film.get('name')))
            break
    await callback.answer()

# Сохраняем фильм в словарь favorites 
@dp.callback_query(F.data.startswith("fav_"))
async def add_to_fav_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    film_name = callback.data.replace("fav_", "", 1)

    if user_id not in favorites:
        favorites[user_id] = []

    if film_name not in favorites[user_id]:
        favorites[user_id].append(film_name)
        await callback.answer(f"«{film_name}» додано в вибране!")
    else:
        await callback.answer("Цей фільм вже є у вибраному!")

# Открываем папку "Вибране"
@dp.callback_query(F.data == "open_fav_folder")
async def open_fav_folder_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    user_favs = favorites.get(user_id, [])

    if not user_favs:
        await callback.answer("Папка «Вибране» поки порожня", show_alert=True)
    else:
        await callback.message.edit_text(
            "<b>Папка «Вибране»:</b>",
            reply_markup=create_fav_folder_keyboard(user_favs)
        )
        await callback.answer()

# Возвращаемся из папки "Вибране" 
@dp.callback_query(F.data == "back_to_all_films")
async def back_to_films_handler(callback: CallbackQuery):
    await callback.message.edit_text(
        "Оберіть фільм зі списку:",
        reply_markup=create_keyboard_inline()
    )
    await callback.answer()

# Открываем список всех доступных жанров по кнопке "За жанром"
@dp.callback_query(F.data == "open_genres")
async def open_genres_handler(callback: CallbackQuery):
    await callback.message.edit_text(
        "<b>Оберіть жанр:</b>",
        reply_markup=create_genres_keyboard()
    )
    await callback.answer()

# Показываем фильмы  которые подходят под выбранный жанр
@dp.callback_query(F.data.startswith("genre_"))
async def show_films_by_genre_handler(callback: CallbackQuery):
    selected_genre = callback.data.replace("genre_", "", 1)
    await callback.message.edit_text(
        f"🎬 <b>Фільми у жанрі «{selected_genre}»:</b>",
        reply_markup=create_films_by_genre_keyboard(selected_genre)
    )
    await callback.answer()

# Открываем список избранного 
@dp.message(FAVORITES_COMMAND)
async def cmd_favorites(message: Message):
    user_id = message.from_user.id
    user_favs = favorites.get(user_id, [])

    if not user_favs:
        await message.answer("Твій список вибраного поки порожній")
    else:
        await message.answer(
            "<b>Твої вибрані фільми:</b>",
            reply_markup=create_fav_folder_keyboard(user_favs)
        )

from states import FilmState
@dp.message(FILMS_COMMAND)
async def add_film_handler(message: Message, state: FSMContext):
    await state.set_state(FilmState.name)
    await message.answer("Введи назву фільму:")


@dp.message(FilmState.name)
async def add_film_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(FilmState.description)
    await message.answer("Введи опис фільму:")

@dp.message(FilmState.description)
async def add_film_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await state.set_state(FilmState.rating)
    await message.answer("Введи рейтинг фільму:")

@dp.message(FilmState.rating)
async def add_film_rating(message: Message, state: FSMContext):
    await state.update_data(rating=message.text)
    await state.set_state(FilmState.actors)
    await message.answer("Введи акторів фільму:")

from data import add_film
from models import FilmModel
from pydantic import ValidationError
@dp.message(FilmState.actors)
async def add_film_actors(message: Message, state: FSMContext):
    await state.update_data(actors=message.text.split())
    film_data = await state.get_data()  # film_data це словник
    await state.clear()
    await message.answer(f"Ось інформація про фільм: {film_data}")
    try:
        new_film = FilmModel(**film_data).model_dump()
    except ValidationError:
        await message.answer("Не правильно введені дані для фільму")
        return
    add_film(new_film)
    await message.answer("Фільм успішно додано")

@dp.message()
async def all_message(message: Message):
    data = get_films()
    for film in data:
        if message.text == film["name"]:
            await message.answer(str(film))
            break
    else:
        await message.answer("Film is not found")

async def main():
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await bot.set_my_commands([com for com in bot_commands_list])
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
