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
        conn = await self.db.getSupabase()
        result = (
            conn.table('leagues')
            .select('id, name, isLegacy, current, year, location, locationName, classification')
            .eq('active', 1)
            .eq('current', 1)
            .order('id', desc=True)
            .execute()
        )

        leagues = result.data or []
        if not leagues:
            return leagues

        tournaments         = self._get_tournaments(conn, leagues)
        last_date_by_league = self._get_last_date_by_league(tournaments)

        for league in leagues:
            league['lastTournamentDate'] = last_date_by_league.get(league['id'])

        return leagues

    def _get_last_date_by_league(self, tournaments):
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

        return last_date_by_league
    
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

        tournaments_res = self._get_tournaments(conn, leagues)

        # count tournaments/players per league and pick most recent tournament (date format: dd/mm/yy)
        tournament_count_by_league, players_count_by_league, last_by_league = (
            self._summarize_tournaments_by_league(tournaments_res)
        )

        last_tournaments = [entry[1] for entry in last_by_league.values()]
        tournament_ids   = [tournament['id'] for tournament in last_tournaments]

        winners_by_tournament = self._get_winners_by_tournament(conn, tournament_ids)

        for league in leagues:
            league_id                  = league['id']
            league['tournamentsCount'] = tournament_count_by_league.get(league_id, 0)
            league['totalPlayers']     = players_count_by_league.get(league_id, 0)

            last = last_by_league.get(league_id)
            if not last:
                league['winner'] = None
                continue

            tournament = last[1]
            winner           = winners_by_tournament.get(tournament['id'])
            league['winner'] = {
                'tournamentId'   : tournament['id'],
                'tournamentName' : tournament['name'],
                'playerId'       : winner['id'] if winner else None,
                'playerName'     : winner['name'] if winner else None,
                'idDeck'         : winner['idDeck'] if winner else None,
            }

        return leagues

    def _get_winners_by_tournament(self, conn, tournament_ids):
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
        
        return winners_by_tournament

    def _get_tournaments(self, conn, leagues):
        league_ids = [league['id'] for league in leagues]

        tournaments_res = (conn.table('tournaments').select('id, name, idLeague, date, players').in_('idLeague', league_ids).execute())

        return tournaments_res.data or []

    
    # get count past leagues - other years
    async def getCountPastLeagues(self):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id', count="exact").eq('active', 1).eq('current', 0).execute()

        return result.count

    # get summary for active/current leagues
    async def getCurrentLeaguesSummary(self):
        conn = await self.db.getSupabase()

        leagues_res = (
            conn.table('leagues')
            .select('id')
            .eq('active', 1)
            .eq('current', 1)
            .execute()
        )
        league_ids = [row['id'] for row in (leagues_res.data or [])]
        if not league_ids:
            return {'activeLeagues': 0, 'totalDecks': 0, 'totalPlayers': 0}

        tournaments_res = (conn.table('tournaments').select('id, players').in_('idLeague', league_ids).execute())

        tournaments    = tournaments_res.data or []
        tournament_ids = [tournament['id'] for tournament in tournaments]
        total_players  = sum(int(tournament.get('players') or 0) for tournament in tournaments)
        total_decks    = self._get_total_decks(conn, tournament_ids)

        return {
            'activeLeagues' : len(league_ids),
            'totalDecks'    : total_decks,
            'totalPlayers'  : total_players
        }

    def _get_total_decks(self, conn, tournament_ids):
        total_decks = 0
        if tournament_ids:
            players_res = (
                conn.table('players')
                .select('idDeck')
                .in_('idTournament', tournament_ids)
                .execute()
            )
            total_decks = len({
                row['idDeck']
                for row in (players_res.data or [])
                if row.get('idDeck') is not None
            })

        return total_decks
    
    # get league info
    async def getLeagueData(self, id):
        conn   = await self.db.getSupabase()
        result = conn.table('leagues').select('id, name, isLegacy, current, year, location, locationName, classification').eq('id', str(id)).execute()
        if not result.data:
            return None
        league = result.data[0]
        
        # get tournaments count for this league
        tournaments_res = conn.table('tournaments').select('id, date').eq('idLeague', int(id)).execute()
        league['tournamentsCount'] = tournaments_res.count if tournaments_res.count is not None else 0
        
        # get last tournament date for this league
        league['lastTournamentDate'] = self._get_last_tournament_date(tournaments_res)
        
        return league

    # get last tournament date for this league
    def _get_last_tournament_date(self, tournaments_res):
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
            return last_date
        else:
            return ''

    # get league tournament average num players
    async def getLeagueAverageData(self, id):
        conn   = await self.db.getSupabase()
        result = conn.table('tournaments').select('id, players').eq('idLeague', str(id)).execute()

        if not result.data:
            return None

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

        tournaments_res = (conn.table('tournaments').select('id, date, players').eq('idLeague', int(id)).execute())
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

        return self._groupAndReorderData(result.data, limit)
    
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

        return self._groupAndReorderData(result.data, limit)
    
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

        return self._groupAndReorderData(result.data, limit)
    
    # get league players: top 8 of each tournament, grouped by player name, ordered by tournament date
    async def getLeaguePlayers(self, idLeague, limit=None):
        conn = await self.db.getSupabase()

        tournaments_res = (conn.table('tournaments').select('id, name, date').eq('idLeague', int(idLeague)).execute())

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

        grouped = self._get_grouped_values(players_res, tournaments_by_id)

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

    def _get_grouped_values(self, players_res, tournaments_by_id):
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

        return grouped
    
    # get tournament idDecks
    def getIdDecks(self, conn, idTournaments):
        if not idTournaments:
            return []

        result = (
            conn.table('players')
            .select('idDeck')
            .in_('idTournament', idTournaments)
            .execute()
        )

        return [row['idDeck'] for row in (result.data or [])]
    
    def getIdTournaments(self, conn, idLeague):
        result = conn.table('tournaments').select('id').eq('idLeague', int(idLeague)).execute()

        idTournaments = []
        for i in result.data:
            idTournaments.append(i['id'])

        return idTournaments

    def _parse_tournament_date(self, date_str):
        date_str = str(date_str or '')
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, '%d/%m/%y')
        except Exception:
            return None

    def _summarize_tournaments_by_league(self, tournaments):
        counts = {}
        players = {}
        last_by_league = {}  # league_id -> (parsed_datetime | None, tournament)

        for tournament in tournaments or []:
            league_id = tournament['idLeague']
            counts[league_id] = counts.get(league_id, 0) + 1
            players[league_id] = players.get(league_id, 0) + int(tournament.get('players') or 0)

            parsed_date = self._parse_tournament_date(tournament.get('date'))
            current = last_by_league.get(league_id)
            if current is None or (
                parsed_date is not None and (current[0] is None or parsed_date > current[0])
            ):
                last_by_league[league_id] = (parsed_date, tournament)

        return counts, players, last_by_league

    # process data
    def _groupAndReorderData(self, result, limit):
        grouped = {}
        for row in result or []:
            name = row['name']
            card = grouped.get(name)
            if card is None:
                grouped[name] = {
                    'name': name,
                    'num': int(row.get('num') or 0),
                    'imgUrl': row.get('imgUrl') or '',
                }
            else:
                card['num'] += int(row.get('num') or 0)
                card['imgUrl'] = row.get('imgUrl') or ''

        return sorted(
            grouped.values(),
            key=lambda x: (x['num'], x['name']),
            reverse=True,
        )[:limit]