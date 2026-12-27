from fastapi import APIRouter, HTTPException, Path, Query
from codes.codes import HTTP_200, HTTP_404, TOP, MAINBOARD, SIDEBOARD, PLAYERS
from typing import Any
from schemas.league import League, IdLeague, HomeLeagues, HomePastLeagues, LeagueAverage, HomePastLeaguesV1, CurrentLeaguesSummary, LeagueChampion
from schemas.stats import Stats, STATS_LIMIT, LeaguePlayersStats
from schemas.card import MAINDECK_CARD, SIDEBOARD_CARD
from schemas.tournament import Tournament
from queries.mysql.leagues import LeagueQueries
from queries.supabase.leagues import LeagueQueries
from cachetools import cached, TTLCache

router = APIRouter(
    prefix = "/api/leagues",
    tags   = ["Leagues"]
)

cache = TTLCache(maxsize=100, ttl=300)  # Cache size of 100 items, expires after 5 minutes


@cached(cache)
@router.get("/all", response_model=list[IdLeague], status_code=HTTP_200, description="All Leagues ids")
async def getAllLeagues() -> Any:
    query  = LeagueQueries()
    result = await query.getAllIdLeagues()

    if not result:
        raise HTTPException(status_code=HTTP_404, detail="Leagues not found")

    return result

@cached(cache)
@router.get("/home", response_model=HomeLeagues, status_code=HTTP_200, description="Leagues info")
async def getLeagueData() -> Any:
    query  = LeagueQueries()
    currentResult = await query.getCurrentLeagues()

    if currentResult is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")
    
    pastResult = await query.getPastLeagues(0, 4)

    if pastResult is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return { 'current' : currentResult, 'past' : pastResult }

@cached(cache)
@router.get("/current", response_model=list[League], status_code=HTTP_200, description="Leagues info")
async def getLeagueData() -> Any:
    query  = LeagueQueries()
    result = await query.getCurrentLeagues()

    if result is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return result


@cached(cache)
@router.get("/current/summary", response_model=CurrentLeaguesSummary, status_code=HTTP_200, description="Current leagues summary")
async def getCurrentLeaguesSummary() -> Any:
    query  = LeagueQueries()
    result = await query.getCurrentLeaguesSummary()

    if result is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return result


@cached(cache)
@router.get("/past", response_model=HomePastLeagues, status_code=HTTP_200, description="Leagues info")
async def getPastLeagues(page: int = Query(1, ge=1), limit: int = Query(5, ge=1, le=100)) -> Any:
    init_range = (page-1) * limit
    end_range  = init_range + (limit-1)

    query  = LeagueQueries()
    total  = await query.getCountPastLeagues()
    result = await query.getPastLeagues(init_range, end_range)

    if result is None or total is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return { 'leagues' : result, 'total' : total }


@cached(cache)
@router.get("/v1/past", response_model=HomePastLeaguesV1, status_code=HTTP_200, description="Past leagues with last tournament winner (v1)")
async def getPastLeaguesV1(page: int = Query(1, ge=1), limit: int = Query(5, ge=1, le=100)) -> Any:
    init_range = (page-1) * limit
    end_range  = init_range + (limit-1)

    query  = LeagueQueries()
    total  = await query.getCountPastLeagues()
    result = await query.getPastLeaguesWithTournamentWinners(init_range, end_range)

    if result is None or total is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return { 'leagues' : result, 'total' : total }


@cached(cache)
@router.get("/{id}", response_model=League, status_code=HTTP_200, description="League info")
async def getLeagueData(id: int = Path(gt = 0, title="Id League", description="League resource identifier")) -> Any:
    query  = LeagueQueries()
    result = await query.getLeagueData(id)

    if result is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return result

@cached(cache)
@router.get("/{id}/average", response_model=LeagueAverage, status_code=HTTP_200, description="League info")
async def getLeagueData(id: int = Path(gt = 0, title="Id League", description="League resource identifier")) -> Any:
    query  = LeagueQueries()
    result = await query.getLeagueAverageData(id)

    if result is None:
        raise HTTPException(status_code=HTTP_404, detail="League not found")

    return result

@cached(cache)
@router.get("/{id}/tournaments", response_model=list[Tournament], status_code=HTTP_200, description="League Tournaments list")
async def getLeagueTournamentsData(id: int = Path(gt = 0, title="Id League", description="League resource identifier")) -> Any:
    query  = LeagueQueries()
    result = await query.getLeagueTournaments(id)
    
    if len(result) == 0:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    return result


@cached(cache)
@router.get("/{id}/champions", response_model=list[LeagueChampion], status_code=HTTP_200, description="League Champions")
async def getLeagueChampions(id: int = Path(gt = 0, title="Id League", description="League resource identifier")) -> Any:
    query  = LeagueQueries()
    result = await query.getLeagueChampions(id)

    if len(result) == 0:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    return result


@cached(cache)
@router.get("/{id}/stats/players", response_model=LeaguePlayersStats, status_code=HTTP_200, description="League Players Stats")
async def getLeaguePlayersStats(id: int = Path(gt = 0, title="Id League", description="League resource identifier")):
    query  = LeagueQueries()
    result = await query.getLeaguePlayers(id, STATS_LIMIT)

    if len(result) == 0:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    return LeaguePlayersStats(players=result)


@cached(cache)
@router.get("/{id}/stats/{options}", response_model=Stats, status_code=HTTP_200, description="League Stats")
async def getLeagueStats(id: int = Path(gt = 0, title="Id League", description="League resource identifier"), options: str = Path(title="League Options", description="League resource options")):
    query = LeagueQueries()

    if options == TOP:
        result = await query.getTopLeagueCards(id, STATS_LIMIT)
    elif options == MAINBOARD:
        result = await query.getLeagueCardsByBoard(id, MAINDECK_CARD, STATS_LIMIT)
    elif options == SIDEBOARD:
        result = await query.getLeagueCardsByBoard(id, SIDEBOARD_CARD, STATS_LIMIT)
    else:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    if len(result) == 0:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    return Stats(stats=result)


@cached(cache)
@router.get("/{id}/cards/{cardType}/stats", response_model=Stats, status_code=HTTP_200, description="League Cards Stats")
async def getLeagueCardStatsByType(id: int = Path(gt = 0, title="Id League", description="League resource identifier"), cardType: str = Path(title="Card Type", description="Card Type to search")):
    query = LeagueQueries()
    cards = await query.getTopLeagueCardSingleType(id, cardType, STATS_LIMIT)

    if len(cards) == 0:
        raise HTTPException(status_code=HTTP_404, detail="No items found")

    return Stats(stats=cards)
    