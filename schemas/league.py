from pydantic import BaseModel, Field

class League(BaseModel):
    id                 : int
    name               : str
    isLegacy           : int
    current            : int
    year               : int
    location           : str | None
    locationName       : str | None
    classification     : str | None
    lastTournamentDate : str | None = None

class IdLeague(BaseModel):
    id : int

class HomeLeagues(BaseModel):
    current : list[League]
    past    : list[League]

class HomePastLeagues(BaseModel):
    leagues : list[League]
    total   : int

class LeagueAverage(BaseModel):
    average : int


class TournamentWinner(BaseModel):
    tournamentId   : int = Field(gt=0)
    playerName     : str | None = None


class LeagueWithTournamentWinners(BaseModel):
    id               : int = Field(gt=0)
    name             : str = Field(min_length=1)
    isLegacy         : int = Field(ge=0, le=1)
    current          : int = Field(ge=0, le=1)
    year             : int = Field(ge=1900, le=2100)
    location         : str | None = None
    locationName     : str | None = None
    classification   : str | None = None
    tournamentsCount : int = Field(ge=0)
    totalPlayers     : int = Field(ge=0)
    winner           : TournamentWinner | None = None


class HomePastLeaguesV1(BaseModel):
    leagues : list[LeagueWithTournamentWinners]
    total   : int = Field(ge=0)


class CurrentLeaguesSummary(BaseModel):
    activeLeagues : int = Field(ge=0)
    totalDecks    : int = Field(ge=0)
    totalPlayers  : int = Field(ge=0)