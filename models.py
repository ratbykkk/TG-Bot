import logging

logger = logging.getLogger(__name__)

from pydantic import BaseModel, Field

class FilmModel(BaseModel):
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)
    rating: float = Field(ge=1, le=10)
    genre: str
    actors: list[str]
    poster: str

