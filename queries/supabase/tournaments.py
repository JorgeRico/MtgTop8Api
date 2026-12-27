# from db.mysql.db import Db
from db.supabase.db import Db

class TournamentQueries:

    def __init__(self):
        self.db = Db()

    # get all tournaments
    async def getAllTournaments(self):
        conn   = await self.db.getSupabase()
        result = conn.table('tournaments').select('id').order("id", desc=True).execute()
        
        return result.data
    
    # get tournament info
    async def getTournaments(self, idTournament):
        conn   = await self.db.getSupabase()
        result = conn.table('tournaments').select('id, name, date, idLeague, players, leagues(isLegacy, year, name)').eq('id', str(idTournament)).order("id", desc=True).execute()

        if not result.data:
            return None
        
        # data conversion - compatibillity with mysql old results
        item = {
            'id'         : result.data[0]['id'], 
            'name'       : result.data[0]['name'], 
            'date'       : result.data[0]['date'], 
            'idLeague'   : result.data[0]['idLeague'], 
            'players'    : result.data[0]['players'], 
            'format'     : result.data[0]['leagues']['isLegacy'],
            'year'       : result.data[0]['leagues']['year'],
            'leagueName' : result.data[0]['leagues']['name']
        }
        
        return item

    # get tournament players and deckname
    async def getTournamentPlayers(self, idTournament):
        conn   = await self.db.getSupabase()
        result = conn.table('players').select('id, name, position, idDeck, decks(name)').eq('idTournament', str(idTournament)).order("position", desc=False).execute()
        
        # data conversion - compatibillity with mysql old results
        values = []
        for i in result.data:
            item = {
                'id'       : i['id'], 
                'name'     : i['name'], 
                'position' : i['position'], 
                'idDeck'   : i['idDeck'], 
                'deckName' : i['decks']['name']
            }
            values.append(item)

        return values
    
    # get tournament top card stats list
    async def getTournamentTopCards(self, idTournament, limit):
        conn    = await self.db.getSupabase()
        idDecks = self.getIdDecks(conn, idTournament)

        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').in_('idDeck', idDecks).order('name', desc=False).execute()

        return self.groupAndReorderData(result.data, limit)
    
    # get tournament card stats list by board type
    async def getTournamentCardsByBoardType(self, idTournament, boardType, limit):
        conn    = await self.db.getSupabase()
        idDecks = self.getIdDecks(conn, idTournament)

        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').eq('board', boardType).in_('idDeck', idDecks).order('name', desc=False).execute()


        return self.groupAndReorderData(result.data, limit)
    
    # get tournament card stats list by card type
    async def getTopTournamentCardByType(self, idTournament, cardType, limit):
        conn    = await self.db.getSupabase()
        idDecks = self.getIdDecks(conn, idTournament)

        # python needs other query to solve 2 joins
        result = conn.table('cards').select('num, name, imgUrl').eq('cardType', cardType).in_('idDeck', idDecks).order('name', desc=False).execute()

        return self.groupAndReorderData(result.data, limit)
    
    # get tournament idDecks
    def getIdDecks(self, conn, idTournament):
        result = (
            conn.table('players')
            .select('idDeck')
            .eq('idTournament', str(idTournament))
            .execute()
        )

        return [row['idDeck'] for row in (result.data or [])]

    # process data
    def groupAndReorderData(self, result, limit):
        grouped = {}
        for row in result or []:
            name = row['name']
            card = grouped.get(name)
            if card is None:
                grouped[name] = {
                    'name'  : name,
                    'num'   : int(row.get('num') or 0),
                    'imgUrl': row.get('imgUrl') or '',
                }
            else:
                card['num']    += int(row.get('num') or 0)
                card['imgUrl'] = row.get('imgUrl') or ''

        return sorted(
            grouped.values(),
            key = lambda x: (x['num'], x['name']),
            reverse = True,
        )[:limit]