# from db.mysql.db import Db
from db.supabase.db import Db
from collections import Counter
import math
from datetime import datetime

class LeagueQueries:

    def __init__(self):
        self.db = Db()

    # get all leagues
    async def getAllIdLeagues(self):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id').eq('active', 1).order("id", desc=True).execute()

        return result.data

    # get active leagues - current year
    async def getCurrentLeagues(self):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id, name, isLegacy, current, year, location, locationName, classification').eq('active', 1).eq('current', 1).order("id", desc=True).execute()

        leagues = result.data or []
        if not leagues:
            return leagues

        league_ids = [league['id'] for league in leagues]
        tournaments_res = (
            conn.table('tournaments')
            .select('idLeague, date')
            .in_('idLeague', league_ids)
            .execute()
        )
        tournaments = tournaments_res.data or []

        last_date_by_league = {}
        for tournament in tournaments:
            league_id = tournament['idLeague']
            date_str = str(tournament.get('date') or '')
            current = last_date_by_league.get(league_id)
            if not date_str:
                continue
            if current is None:
                last_date_by_league[league_id] = date_str
                continue
            try:
                if datetime.strptime(date_str, '%d/%m/%y') > datetime.strptime(current, '%d/%m/%y'):
                    last_date_by_league[league_id] = date_str
            except Exception:
                # if date parsing fails, keep the existing selection
                pass

        for league in leagues:
            league['lastTournamentDate'] = last_date_by_league.get(league['id'])

        return leagues
    
    # get past leagues - other years
    async def getPastLeagues(self, init_range, end_range):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id, name, isLegacy, current, year, location, locationName, classification').eq('active', 1).eq('current', 0).range(init_range, end_range).order("year", desc=True).execute()

        return result.data

    # get past leagues with winner of the most recent (last) tournament per league
    async def getPastLeaguesWithTournamentWinners(self, init_range, end_range):
        conn = await self.db.getSupabase()
        leagues_res = (
            conn.table('leagues')
            .select('id, name, isLegacy, current, year, location, locationName, classification')
            .eq('active', 1).eq('current', 0)
            .range(init_range, end_range)
            .order('year', desc=True)
            .execute()
        )
        leagues = leagues_res.data or []
        if not leagues:
            return leagues

        league_ids = [league['id'] for league in leagues]

        tournaments_res = (
            conn.table('tournaments')
            .select('id, name, idLeague, date, players')
            .in_('idLeague', league_ids)
            .execute()
        )
        tournaments = tournaments_res.data or []

        # count tournaments/players per league and pick most recent tournament (date format: dd/mm/yy)
        tournament_count_by_league = {}
        players_count_by_league = {}
        last_tournament_by_league = {}
        for tournament in tournaments:
            league_id = tournament['idLeague']
            tournament_count_by_league[league_id] = tournament_count_by_league.get(league_id, 0) + 1
            players_count_by_league[league_id] = players_count_by_league.get(league_id, 0) + int(tournament.get('players') or 0)

            current = last_tournament_by_league.get(league_id)
            if current is None:
                last_tournament_by_league[league_id] = tournament
                continue
            try:
                current_date = datetime.strptime(str(current.get('date', '')), '%d/%m/%y')
                new_date = datetime.strptime(str(tournament.get('date', '')), '%d/%m/%y')
                if new_date > current_date:
                    last_tournament_by_league[league_id] = tournament
            except Exception:
                # if date parsing fails, keep the existing selection
                pass

        last_tournaments = list(last_tournament_by_league.values())
        tournament_ids = [tournament['id'] for tournament in last_tournaments]

        winners_by_tournament = {}
        if tournament_ids:
            players_res = (
                conn.table('players')
                .select('id, name, idDeck, idTournament')
                .in_('idTournament', tournament_ids)
                .eq('position', 1)
                .execute()
            )
            for player in (players_res.data or []):
                # keep first if duplicates exist
                winners_by_tournament.setdefault(player['idTournament'], player)

        for league in leagues:
            league['tournamentsCount'] = tournament_count_by_league.get(league['id'], 0)
            league['totalPlayers'] = players_count_by_league.get(league['id'], 0)
            tournament = last_tournament_by_league.get(league['id'])
            if not tournament:
                league['winner'] = None
                continue

            winner = winners_by_tournament.get(tournament['id'])
            league['winner'] = {
                'tournamentId': tournament['id'],
                'tournamentName': tournament['name'],
                'playerId': winner['id'] if winner else None,
                'playerName': winner['name'] if winner else None,
                'idDeck': winner['idDeck'] if winner else None,
            }

        return leagues
    
    # get count past leagues - other years
    async def getCountPastLeagues(self):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id', count="exact").eq('active', 1).eq('current', 0).execute()

        return result.count

    # get summary for active/current leagues
    async def getCurrentLeaguesSummary(self):
        conn = await self.db.getSupabase()

        leagues_res = conn.table('leagues').select('id', count="exact").eq('active', 1).eq('current', 1).execute()
        league_rows = leagues_res.data or []
        league_ids = [league['id'] for league in league_rows]
        active_leagues = leagues_res.count if leagues_res.count is not None else len(league_rows)

        if not league_ids:
            return {
                'activeLeagues': active_leagues,
                'totalDecks': 0,
                'totalPlayers': 0
            }

        tournaments_res = conn.table('tournaments').select('id, players').in_('idLeague', league_ids).execute()
        tournaments = tournaments_res.data or []
        tournament_ids = [tournament['id'] for tournament in tournaments]
        total_players = sum(int(tournament.get('players') or 0) for tournament in tournaments)

        total_decks = 0
        if tournament_ids:
            players_res = conn.table('players').select('idDeck').in_('idTournament', tournament_ids).execute()
            player_rows = players_res.data or []
            deck_ids = [row['idDeck'] for row in player_rows if row.get('idDeck') is not None]
            total_decks = len(set(deck_ids))

        return {
            'activeLeagues': active_leagues,
            'totalDecks': total_decks,
            'totalPlayers': total_players
        }
    
    # get league info
    async def getLeagueData(self, id):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id, name, isLegacy, current, year, location, locationName, classification').eq('id', str(id)).execute()
        league = result.data[0]
        
        # get tournaments count for this league
        tournaments_res = conn.table('tournaments').select('id, date').eq('idLeague', int(id)).execute()
        league['tournamentsCount'] = tournaments_res.count if tournaments_res.count is not None else 0
        
        # get last tournament date for this league
        if tournaments_res.data and len(tournaments_res.data) > 0:
            last_date = ''
            for tournament in tournaments_res.data:
                date_str = tournament.get('date') or ''
                if not date_str:
                    continue
                try:
                    if last_date == '':
                        last_date = date_str
                    else:
                        # Compare dates in dd/mm/yy format
                        if datetime.strptime(date_str, '%d/%m/%y') > datetime.strptime(last_date, '%d/%m/%y'):
                            last_date = date_str
                except Exception:
                    # if date parsing fails, keep the existing selection
                    pass
            league['lastTournamentDate'] = last_date
        else:
            league['lastTournamentDate'] = ''
        
        return league

    # get league tournament average num players
    async def getLeagueAverageData(self, id):
        conn   = await self.db.getSupabase()
        result = conn.table('tournaments').select('id, players').eq('idLeague', str(id)).execute()

        total = 0
        for i in result.data:
            total += i['players']

        return {'average': math.ceil(total/len(result.data))}

    # get league tournaments list
    async def getLeagueTournaments(self, id):
        conn   = await self.db.getSupabase()
        result = conn.table('tournaments').select('id, name, date, idLeague, players, leagues(isLegacy, year, name)').eq('idLeague', str(id)).execute()

        # data conversion - compatibillity with mysql old results
        values = []
        for i in result.data:
            item = {
                'id'         : i['id'], 
                'name'       : i['name'], 
                'date'       : i['date'], 
                'idLeague'   : i['idLeague'], 
                'players'    : i['players'], 
                'format'     : i['leagues']['isLegacy'],
                'year'       : result.data[0]['leagues']['year'],
                'leagueName' : result.data[0]['leagues']['name']
            }
            values.append(item)

        #sort by date descending
        values.sort(key=lambda x: datetime.strptime(x['date'], '%d/%m/%y'), reverse=True)

        return values

    # get league champions: position 1 player of each tournament, ordered by date descending
    async def getLeagueChampions(self, id):
        conn = await self.db.getSupabase()

        tournaments_res = (
            conn.table('tournaments')
            .select('id, date, players')
            .eq('idLeague', int(id))
            .execute()
        )
        tournaments = tournaments_res.data or []
        if not tournaments:
            return []

        tournaments_by_id = {tournament['id']: tournament for tournament in tournaments}

        # python needs other query to solve 2 joins
        players_res = (
            conn.table('players')
            .select('name, position, idTournament, decks(name)')
            .in_('idTournament', list(tournaments_by_id))
            .eq('position', 1)
            .execute()
        )

        winners_by_tournament = {}
        for player in players_res.data or []:
            # keep first if duplicates exist
            winners_by_tournament.setdefault(player['idTournament'], player)

        def parseTournamentDate(date_str):
            try:
                return datetime.strptime(str(date_str or ''), '%d/%m/%y')
            except Exception:
                return datetime.min

        champions = []
        for tournament in sorted(tournaments, key=lambda item: parseTournamentDate(item.get('date')), reverse=True):
            winner = winners_by_tournament.get(tournament['id'])
            if not winner:
                continue

            name = str(winner.get('name') or '').strip()
            if not name:
                continue

            decks = winner.get('decks')
            if isinstance(decks, list):
                decks = decks[0] if decks else {}

            champions.append({
                'playerName'     : name,
                'deckName'       : (decks or {}).get('name') or '',
                'tournamentDate' : tournament.get('date') or '',
                'numPlayers'     : int(tournament.get('players') or 0),
            })

        return champions
    
    # get league top cards stats
    async def getTopLeagueCards(self, idLeague, limit):
        conn = await self.db.getSupabase()

        idTournaments = self.getIdTournaments(conn, idLeague)
        if idTournaments == []:
            return []
        
        idDecks = self.getIdDecks(conn, idTournaments)
        if idDecks == []:
            return []
        
        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').in_('idDeck', idDecks).order('name', desc=False).execute()

        return self.groupAndReorderData(result.data, limit)
    
    # league card stats by card type
    async def getTopLeagueCardSingleType(self, idLeague, cardType, limit):
        conn = await self.db.getSupabase()
        
        idTournaments = self.getIdTournaments(conn, idLeague)
        if idTournaments == []:
            return []
        
        idDecks = self.getIdDecks(conn, idTournaments)
        if idDecks == []:
            return []
        
        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').eq('cardType', cardType).in_('idDeck', idDecks).order('name', desc=False).execute()

        return self.groupAndReorderData(result.data, limit)
    
    # league card stats by board type
    async def getLeagueCardsByBoard(self, idLeague, boardType, limit):
        conn = await self.db.getSupabase()

        idTournaments = self.getIdTournaments(conn, idLeague)
        if idTournaments == []:
            return []
        
        idDecks = self.getIdDecks(conn, idTournaments)
        if idDecks == []:
            return []

        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').eq('board', boardType).in_('idDeck', idDecks).order('name', desc=False).execute()

        return self.groupAndReorderData(result.data, limit)
    
    # get league players: top 8 of each tournament, grouped by player name, ordered by tournament date
    async def getLeaguePlayers(self, idLeague, limit=None):
        conn = await self.db.getSupabase()

        tournaments_res = (
            conn.table('tournaments')
            .select('id, name, date')
            .eq('idLeague', int(idLeague))
            .execute()
        )
        tournaments = tournaments_res.data or []
        if not tournaments:
            return []

        tournaments_by_id = {tournament['id']: tournament for tournament in tournaments}

        # python needs other query to solve 2 joins
        players_res = (
            conn.table('players')
            .select('name, position, idTournament, decks(name)')
            .in_('idTournament', list(tournaments_by_id))
            .lte('position', 8)
            .execute()
        )

        def parseTournamentDate(date_str):
            try:
                return datetime.strptime(str(date_str or ''), '%d/%m/%y')
            except Exception:
                return datetime.min

        grouped = {}
        for player in players_res.data or []:
            name = str(player.get('name') or '').strip()
            tournament = tournaments_by_id.get(player.get('idTournament'))
            if not name or not tournament:
                continue

            decks = player.get('decks')
            if isinstance(decks, list):
                decks = decks[0] if decks else {}

            entry = {
                'name'           : name,
                'position'       : player['position'],
                'tournament'     : tournament['name'],
                'tournamentDate' : tournament['date'],
                'deckName'       : (decks or {}).get('name') or '',
            }
            grouped.setdefault(name, []).append(entry)

        for entries in grouped.values():
            entries.sort(key=lambda entry: (
                parseTournamentDate(entry['tournamentDate']),
                -int(entry['position']),
            ), reverse=True)

        # return all top-8 entries for every player, ordered by most top-8 appearances first
        return [
            {'name': name, 'results': grouped[name]}
            for name in sorted(
                grouped,
                key=lambda name: (-len(grouped[name]), name.lower()),
            )
        ]
    
    # get tournament idDecks
    def getIdDecks(self, conn, idTournaments):
        result = conn.table('players').select('idDeck').in_('idTournament', idTournaments).execute()

        idDecks = []
        for i in result.data:
            idDecks.append(i['idDeck'])

        return idDecks
    
    def getIdTournaments(self, conn, idLeague):
        result = conn.table('tournaments').select('id').eq('idLeague', int(idLeague)).execute()

        idTournaments = []
        for i in result.data:
            idTournaments.append(i['id'])

        return idTournaments

    # process data
    def groupAndReorderData(self, result, limit):
        allCards = []
        for item in result:
            if item['name'] not in allCards:
                allCards.append(item['name'])

        finalResult = []
        for item in allCards:
            total = 0
            img   = ""
            
            for xitem in result:
                if xitem['name'] == item:
                    total = total + int(xitem['num'])
                    img   = xitem['imgUrl']

            item = {
                "name" : item,
                "num"  : total,
                "imgUrl" : img
            }

            finalResult.append(item)

        values  = sorted(finalResult, key=lambda x: (x['num'], x['name']))
        reverse = values[::-1]
        result  = reverse[0:limit]

        return result