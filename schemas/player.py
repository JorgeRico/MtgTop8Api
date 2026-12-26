from pydantic import BaseModel, Field

class Player(BaseModel):
    id       : int 
    name     : str
    position : int
    idDeck   : int

class PlayerWithDeck(BaseModel):
    id       : int 
    name     : str
    position : int
    idDeck   : int
    deckName : str

class PlayerStats(BaseModel):
    num  : int 
    name : str

class LeaguePlayerResult(BaseModel):
    name           : str = Field(min_length=1)
    position       : int = Field(ge=1)
    tournament     : str = Field(min_length=1)
    tournamentDate : str = Field(min_length=1)
    deckName       : str = ""

class LeaguePlayerGroup(BaseModel):
    name    : str = Field(min_length=1)
    results : list[LeaguePlayerResult]