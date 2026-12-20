from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field

class MovieGenre(str, Enum):
    SHORT = "Short"
    DRAMA = "Drama"
    ADVENTURE = "Adventure"
    CRIME = "Crime"
    BIOGRAPHY = "Biography"
    WESTERN = "Western"
    FANTASY = "Fantasy"
    ACTION = "Action"
    MYSTERY = "Mystery"
    MUSICAL = "Musical"
    THRILLER = "Thriller"
    HISTORY = "History"
    DOCUMENTARY = "Documentary"
    SPORT = "Sport"
    HORROR = "Horror"
    NEWS = "News"
    FILM_NOIR = "Film-Noir"
    MUSIC = "Music"
    TALK_SHOW = "Talk-Show"
    WAR = "War"
    SCI_FI = "Sci-Fi"
    ROMANCE = "Romance"
    ANIMATION = "Animation"
    COMEDY = "Comedy"
    FAMILY = "Family"


class UserSessionContext(BaseModel):
    session_id: str
    preferred_genres: list[MovieGenre]
    expires_at: datetime
    

class UserRequest(BaseModel):
    prompt: str


class InitSessionRequest(BaseModel):
    preferred_genres: list[MovieGenre] = Field(min_length=1)


class InitSessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
