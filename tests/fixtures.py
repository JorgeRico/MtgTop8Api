"""Shared dataset covering all API endpoints."""

TABLES = {
    'leagues': [
        {'id': 7, 'name': 'Current Legacy', 'isLegacy': 1, 'current': 1, 'active': 1,
         'year': 2025, 'location': 'MAD', 'locationName': 'Madrid', 'classification': 'A'},
        {'id': 8, 'name': 'Current Standard', 'isLegacy': 0, 'current': 1, 'active': 1,
         'year': 2025, 'location': 'BCN', 'locationName': 'Barcelona', 'classification': 'B'},
        {'id': 20, 'name': 'Past League 2024', 'isLegacy': 1, 'current': 0, 'active': 1,
         'year': 2024, 'location': 'VAL', 'locationName': 'Valencia', 'classification': 'A'},
        {'id': 21, 'name': 'Past League 2023', 'isLegacy': 0, 'current': 0, 'active': 1,
         'year': 2023, 'location': 'SEV', 'locationName': 'Sevilla', 'classification': 'B'},
        {'id': 99, 'name': 'Inactive League', 'isLegacy': 0, 'current': 0, 'active': 0,
         'year': 2022, 'location': 'BIL', 'locationName': 'Bilbao', 'classification': 'C'},
    ],
    'tournaments': [
        {'id': 101, 'name': 'T101', 'date': '01/01/25', 'idLeague': 7, 'players': 64},
        {'id': 102, 'name': 'T102', 'date': '15/06/25', 'idLeague': 7, 'players': 128},
        {'id': 103, 'name': 'T103', 'date': '20/03/25', 'idLeague': 7, 'players': 32},
        {'id': 104, 'name': 'T104', 'date': '10/05/25', 'idLeague': 8, 'players': 16},
        {'id': 400, 'name': 'Empty T', 'date': '01/01/25', 'idLeague': 7, 'players': 0},
        {'id': 201, 'name': 'T201', 'date': '01/02/24', 'idLeague': 20, 'players': 32},
        {'id': 202, 'name': 'T202', 'date': '10/10/24', 'idLeague': 20, 'players': 64},
        {'id': 301, 'name': 'T301', 'date': '05/05/23', 'idLeague': 21, 'players': 8},
    ],
    'decks': [
        {'id': 1, 'name': 'Boros Burn'},
        {'id': 2, 'name': 'Dimir Control'},
        {'id': 3, 'name': 'Mono Green'},
        {'id': 4, 'name': 'Red Aggro'},
    ],
    'players': [
        {'id': 1, 'name': 'Alice', 'position': 1, 'idDeck': 1, 'idTournament': 101},
        {'id': 2, 'name': 'Bob', 'position': 2, 'idDeck': 2, 'idTournament': 101},
        {'id': 3, 'name': 'Carol', 'position': 3, 'idDeck': 3, 'idTournament': 101},
        {'id': 4, 'name': 'Dave', 'position': 1, 'idDeck': 2, 'idTournament': 102},
        {'id': 5, 'name': 'Eve', 'position': 2, 'idDeck': 4, 'idTournament': 102},
        {'id': 6, 'name': 'Alice', 'position': 1, 'idDeck': 3, 'idTournament': 103},
        {'id': 7, 'name': 'Frank', 'position': 9, 'idDeck': 1, 'idTournament': 103},
        {'id': 8, 'name': 'Grace', 'position': 1, 'idDeck': 1, 'idTournament': 104},
        {'id': 9, 'name': 'Heidi', 'position': 1, 'idDeck': 1, 'idTournament': 201},
        {'id': 10, 'name': 'Ivan', 'position': 1, 'idDeck': 2, 'idTournament': 202},
    ],
    'cards': [
        {'id': 1, 'name': 'Lightning Bolt', 'num': 4, 'cardType': 'Instant',
         'board': 'md', 'imgUrl': 'bolt.png', 'idDeck': 1},
        {'id': 2, 'name': 'Mountain', 'num': 20, 'cardType': 'Land',
         'board': 'md', 'imgUrl': 'mountain.png', 'idDeck': 1},
        {'id': 3, 'name': 'Lightning Bolt', 'num': 2, 'cardType': 'Instant',
         'board': 'sb', 'imgUrl': 'bolt.png', 'idDeck': 1},
        {'id': 4, 'name': 'Lightning Bolt', 'num': 3, 'cardType': 'Instant',
         'board': 'md', 'imgUrl': 'bolt.png', 'idDeck': 2},
        {'id': 5, 'name': 'Counterspell', 'num': 4, 'cardType': 'Instant',
         'board': 'md', 'imgUrl': 'counter.png', 'idDeck': 2},
        {'id': 6, 'name': 'Counterspell', 'num': 2, 'cardType': 'Instant',
         'board': 'sb', 'imgUrl': 'counter.png', 'idDeck': 2},
        {'id': 7, 'name': 'Forest', 'num': 22, 'cardType': 'Land',
         'board': 'md', 'imgUrl': 'forest.png', 'idDeck': 3},
        {'id': 8, 'name': 'Mountain', 'num': 18, 'cardType': 'Land',
         'board': 'md', 'imgUrl': 'mountain.png', 'idDeck': 4},
    ],
}


def make_tables(overrides=None):
    tables = {name: [dict(row) for row in rows] for name, rows in TABLES.items()}
    if overrides:
        for name, rows in overrides.items():
            tables[name] = [dict(row) for row in rows]
    return tables
