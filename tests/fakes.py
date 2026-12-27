"""In-memory Supabase double for API tests (no live Supabase credentials needed)."""
from types import SimpleNamespace

RELATED_FK = {
    'leagues': 'idLeague',
    'decks': 'idDeck',
}


def _parse_select(select_arg):
    """Split a PostgREST select string into plain columns and `table(fields)` joins."""
    columns, joins = [], []
    depth = 0
    token = ''
    for char in select_arg:
        if char == '(':
            depth += 1
            token += char
        elif char == ')':
            depth -= 1
            token += char
        elif char == ',' and depth == 0:
            _add_select_token(token.strip(), columns, joins)
            token = ''
        else:
            token += char
    if token.strip():
        _add_select_token(token.strip(), columns, joins)
    return columns, joins


def _add_select_token(token, columns, joins):
    if '(' in token:
        table, fields = token.split('(', 1)
        fields = fields.rstrip(')')
        joins.append((table.strip(), [f.strip() for f in fields.split(',') if f.strip()]))
    elif token:
        columns.append(token)


class FakeRequest:
    def __init__(self, tables, name):
        self._tables = tables
        self._name = name
        self._filters = []
        self._order = None
        self._range = None
        self._select = '*'
        self._count = False

    def select(self, *args, **kwargs):
        self._select = ','.join(args) if args else '*'
        self._count = 'count' in kwargs
        return self

    def eq(self, column, value):
        self._filters.append(lambda row: str(row.get(column)) == str(value))
        return self

    def in_(self, column, values):
        values = list(values or [])
        self._filters.append(lambda row: row.get(column) in values)
        return self

    def lte(self, column, value):
        self._filters.append(lambda row: row.get(column) <= value)
        return self

    def order(self, column, desc=False):
        self._order = (column, desc)
        return self

    def range(self, init_range, end_range):
        self._range = (init_range, end_range)
        return self

    def execute(self):
        rows = [dict(row) for row in self._tables.get(self._name, [])]
        for predicate in self._filters:
            rows = [row for row in rows if predicate(row)]

        if self._order:
            column, desc = self._order
            rows.sort(key=lambda row: (row.get(column) is None, row.get(column)), reverse=desc)

        if self._range:
            start, end = self._range
            rows = rows[start:end + 1]

        rows = self._project(rows)
        return SimpleNamespace(data=rows, count=len(rows) if self._count else None)

    def _project(self, rows):
        columns, joins = _parse_select(self._select)
        if '*' in columns:
            columns = []
        projected = []
        for row in rows:
            item = {col: row[col] for col in columns if col in row} if columns else dict(row)
            for table, fields in joins:
                fk = RELATED_FK.get(table)
                related = None
                if fk is not None:
                    matches = [
                        candidate for candidate in self._tables.get(table, [])
                        if str(candidate.get('id')) == str(row.get(fk))
                    ]
                    if matches:
                        related = {f: matches[0][f] for f in fields if f in matches[0]}
                item[table] = related
            projected.append(item)
        return projected


class FakeSupabase:
    def __init__(self, tables):
        self._tables = tables

    def table(self, name):
        return FakeRequest(self._tables, name)


class FakeDb:
    tables = {}

    async def getSupabase(self):
        return FakeSupabase(self.tables)
