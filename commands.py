import logging

logger = logging.getLogger(__name__)

from aiogram.filters import Command
from aiogram.types.bot_command import BotCommand

START_COMMAND = Command("start")
START_BOTCOMMAND = BotCommand(command="start", description="Почати розмову")

HELP_COMMAND = Command("help")
HELP_BOTCOMMAND = BotCommand(command="help", description="Список команд")

FILMS_COMMAND = Command("films")
FILMS_BOTCOMMAND = BotCommand(command="films", description="Список фільмів")

FAVORITES_COMMAND = Command("favorites")
FAVORITES_BOTCOMMAND = BotCommand(command="favorites", description="Вибрані фільми")

bot_commands_list = [START_BOTCOMMAND, HELP_BOTCOMMAND, FILMS_BOTCOMMAND, FAVORITES_BOTCOMMAND ]
