from aiogram.fsm.state import State, StatesGroup

class FilmState(StatesGroup):
    name = State()
    description = State()
    rating = State()
    genre = State()
    actors = State()
    posters = State()