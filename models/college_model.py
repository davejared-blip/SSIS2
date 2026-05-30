import re
from db.connection import db_cursor

CODE_PATTERN = re.compile(r"^[A-Z]+$")

COLLEGE_SORT_FIELDS = {
    "code": "code",
    "name": "name"
}

DEFAULT_PAGE_SIZE = 20


def _normalize_sort(sort_by):
    return COLLEGE_SORT_FIELDS.get(sort_by, "code")


def _positive_int(value, default):
    try:
        return max(int(value), 1)
    except (TypeError, ValueError):
        return default


def _validate_college_data(data):
    code = str(data.get("code", "")).strip()
    name = str(data.get("name", "")).strip()
    if not code or not name:
        raise ValueError("Code and name are required.")
    if not CODE_PATTERN.match(code):
        raise ValueError("College code must contain uppercase letters only.")
    return {"code": code, "name": name}


def list_colleges(query):
    search = query.get("search", "").strip()
    sort_by = _normalize_sort(query.get("sort_by", "code"))
    sort_dir = query.get("sort_dir", "asc").lower()
    if sort_dir not in ("asc", "desc"):
        sort_dir = "asc"

    page = _positive_int(query.get("page", 1), 1)
    page_size = _positive_int(query.get("page_size", DEFAULT_PAGE_SIZE), DEFAULT_PAGE_SIZE)
    offset = (page - 1) * page_size

    where_clauses = []
    params = []
    if search:
        search_lower = search.lower()
        regex = f"(^|[^[:alnum:]]){re.escape(search_lower)}([^[:alnum:]]|$)"
        where_clauses.append("(code LIKE %s OR LOWER(name) REGEXP %s)")
        params.extend([f"%{search_lower}%", regex])

    where_clause = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    count_sql = f"SELECT COUNT(*) FROM college {where_clause}"
    select_sql = f"""
        SELECT code, name
        FROM college
        {where_clause}
        ORDER BY {sort_by} {sort_dir}
        LIMIT %s OFFSET %s
    """

    with db_cursor(dictionary=True) as cursor:
        cursor.execute(count_sql, params)
        total = cursor.fetchone()["COUNT(*)"]
        cursor.execute(select_sql, params + [page_size, offset])
        rows = cursor.fetchall()
    return {"rows": rows, "total": total}


def list_college_options():
    with db_cursor(dictionary=True) as cursor:
        cursor.execute("SELECT code, name FROM college ORDER BY code")
        return cursor.fetchall()


def get_college(code):
    with db_cursor(dictionary=True) as cursor:
        cursor.execute("SELECT code, name FROM college WHERE code = %s", (code,))
        return cursor.fetchone()


def add_college(data):
    cleaned = _validate_college_data(data)
    with db_cursor(write=True) as cursor:
        cursor.execute(
            "INSERT INTO college (code, name) VALUES (%s, %s)",
            (cleaned["code"], cleaned["name"]),
        )


def update_college(code, data):
    cleaned = _validate_college_data(data)
    with db_cursor(write=True) as cursor:
        cursor.execute(
            "UPDATE college SET code = %s, name = %s WHERE code = %s",
            (cleaned["code"], cleaned["name"], code),
        )


def delete_college(code):
    with db_cursor(write=True) as cursor:
        cursor.execute("DELETE FROM college WHERE code = %s", (code,))


def count_colleges():
    with db_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM college")
        return cursor.fetchone()[0]
