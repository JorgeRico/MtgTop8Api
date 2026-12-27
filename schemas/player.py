from pydantic import BaseModel, Field

class Player(BaseModel):
    id       : int = Field(ge=1) 
    name     : str = Field(min_length=1)
    position : int = Field(ge=1)
    idDeck   : int = Field(ge=1)

class PlayerWithDeck(BaseModel):
    id       : int = Field(ge=1)
    name     : str = Field(min_length=1)
    position : int = Field(ge=1)
    idDeck   : int = Field(ge=1)
    deckName : str = Field(min_length=1)

class PlayerStats(BaseModel):
    num  : int = Field(ge=1)
    name : str = Field(min_length=1)

class LeaguePlayerResult(BaseModel):
    name           : str = Field(min_length=1)
    position       : int = Field(ge=1)
    tournament     : str = Field(min_length=1)
    tournamentDate : str = Field(min_length=1)
    deckName       : str = ""

class LeaguePlayerGroup(BaseModel):
    name    : str = Field(min_length=1)
    results : list[LeaguePlayerResult]