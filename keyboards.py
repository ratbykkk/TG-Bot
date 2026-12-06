import logging
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from data import get_films

logger = logging.getLogger(__name__)

def create_keyboard_reply():
    data = get_films()
    builder = ReplyKeyboardBuilder()
    for film in data:
        builder.add(KeyboardButton(text=film["name"]))
    builder.adjust(2)
    return builder.as_markup()

# Главное меню фильмов 
def create_keyboard_inline():
    data = get_films()
    builder = InlineKeyboardBuilder()
    
    for film in data:
        builder.button(text=film["name"], callback_data=f"film_{film['name']}")
    builder.adjust(2)
    
    # Нижний ряд с двумя полезными кнопками
    builder.row(
        InlineKeyboardButton(text="Вибране", callback_data="open_fav_folder"),
        InlineKeyboardButton(text="За жанром", callback_data="open_genres")
    )
    return builder.as_markup()

# Клавиатура со списком всех доступных жанров из базы
def create_genres_keyboard():
    data = get_films()
    builder = InlineKeyboardBuilder()
    
    # Собираем уникальные жанры 
    genres = set()
    for film in data:
        if film.get("genre"):
            genres.add(film["genre"])
            
    for genre in genres:
        builder.button(text=genre, callback_data=f"genre_{genre}")
    builder.adjust(2)
    
    builder.row(InlineKeyboardButton(text="Назад", callback_data="back_to_all_films"))
    return builder.as_markup()

# Клавиатура с фильмами только выбранного жанра
def create_films_by_genre_keyboard(selected_genre: str):
    data = get_films()
    builder = InlineKeyboardBuilder()
    
    for film in data:
        if film.get("genre", "").lower() == selected_genre.lower():
            builder.button(text=film["name"], callback_data=f"film_{film['name']}")
    builder.adjust(2)
    
    builder.row(InlineKeyboardButton(text="До жанрів", callback_data="open_genres"))
    return builder.as_markup()

# Клавиатура ВНУТРИ папки "Вибране"
def create_fav_folder_keyboard(fav_films: list):
    builder = InlineKeyboardBuilder()
    for film_name in fav_films:
        builder.button(text=f"{film_name}", callback_data=f"film_{film_name}")
    builder.adjust(2)
    
    builder.row(InlineKeyboardButton(text="Назад", callback_data="back_to_all_films"))
    return builder.as_markup()

# Кнопка "В избранное" под описанием фильма
def fav_button(film_name: str):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="В избранное", callback_data=f"fav_{film_name}")]
    ])
    return keyboard



