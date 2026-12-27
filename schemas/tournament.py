from pydantic import BaseModel, Field

class Tournament(BaseModel):
    id         : int = Field(ge=0)
    name       : str = Field(default="-", min_length=1)
    date       : str = Field(default="-", min_length=1)
    idLeague   : int = Field(ge=0)
    players    : int = Field(ge=0)
    format     : int = Field(ge=0)
    leagueName : str = Field(default="-", min_length=1)
    year       : int = Field(ge=0)

class IdTournament(BaseModel):
    id : int = Field(ge=0)