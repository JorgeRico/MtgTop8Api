from pydantic import BaseModel
from schemas.card import TopCard
from schemas.player import LeaguePlayerGroup

STATS_LIMIT = 15

class Stats(BaseModel):
    stats : list[TopCard]

class LeaguePlayersStats(BaseModel):
    players : list[LeaguePlayerGroup]
