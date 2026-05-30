import re
from db.connection import db_cursor

CODE_PATTERN = re.compile(r"^[A-Z]+$")

PROGRAM_SORT_FIELDS = {
    "code": "program.code",
    "name": "program.name",
    "college": "college.name"
}

DEFAULT_PAGE_SIZE = 20


def short_program_name(name):
    aliases = {
        "BEED": "Bachelor of Elementary Education",
        "BPA": "Bachelor of Public Administration",
        "BPED": "Bachelor of Physical Education",
        "BPEd": "Bachelor of Physical Education",
        "DVM": "Doctor of Veterinary Medicine",
    }
    if name in aliases:
        return aliases[name]

    label = re.sub(r"^Bachelor of Science in Agriculture", "BS Agriculture", name)
    label = re.sub(r"^Bachelor of Science in ", "BS in ", label)
    label = re.sub(r"^Bachelor of Arts in ", "BA in ", label)
    label = re.sub(r"^Bachelor of Elementary Education$", "Bachelor of Elementary Education", label)
    label = re.sub(r"^Bachelor of Secondary Education major in ", "BSEd ", label)
    label = re.sub(r"^Bachelor of Technical Vocational Teacher Education major in ", "BTVTEd ", label)
    label = re.sub(r"^Bachelor of Physical Education$", "Bachelor of Physical Education", label)
    label = re.sub(r"^Bachelor of Public Administration$", "Bachelor of Public Administration", label)
    label = re.sub(r"^Doctor of Veterinary Medicine$", "Doctor of Veterinary Medicine", label)
    label = label.replace(" major in ", " (")
    if "(" in label and not label.endswith(")"):
        label += ")"
    return label


def _attach_display_names(rows):
    for row in rows:
        row["display_name"] = short_program_name(row["name"])
    return rows


def _normalize_sort(sort_by):
    return PROGRAM_SORT_FIELDS.get(sort_by, "program.code")


def _positive_int(value, default):
    try:
        return max(int(value), 1)
    except (TypeError, ValueError):
        return default


def _validate_program_data(data):
    code = str(data.get("code", "")).strip()
    name = str(data.get("name", "")).strip()
    college = str(data.get("college", "")).strip()
    if not code or not name or not college:
        raise ValueError("Code, name, and college are required.")
    if not CODE_PATTERN.match(code):
        raise ValueError("Program code must contain uppercase letters only.")
    return {"code": code, "name": name, "college": college}


def _ensure_college_exists(cursor, code):
    cursor.execute("SELECT 1 FROM college WHERE code = %s", (code,))
    if not cursor.fetchone():
        raise ValueError(f"College '{code}' does not exist.")


def list_programs(query):
    search = query.get("search", "").strip()
    college = query.get("college", "").strip()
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
        where_clauses.append("(LOWER(program.code) LIKE %s OR LOWER(program.name) REGEXP %s)")
        params.extend([f"%{search_lower}%", regex])
    if college:
        where_clauses.append("program.college = %s")
        params.append(college)

    where_clause = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    count_sql = f"SELECT COUNT(*) FROM program LEFT JOIN college ON program.college = college.code {where_clause}"
    select_sql = f"""
        SELECT program.code,
               program.name,
               program.college AS college_code,
               college.name AS college_name
        FROM program
        LEFT JOIN college ON program.college = college.code
        {where_clause}
        ORDER BY {sort_by} {sort_dir}
        LIMIT %s OFFSET %s
    """

    with db_cursor(dictionary=True) as cursor:
        cursor.execute(count_sql, params)
        total = cursor.fetchone()["COUNT(*)"]
        cursor.execute(select_sql, params + [page_size, offset])
        rows = _attach_display_names(cursor.fetchall())
    return {"rows": rows, "total": total}


def list_program_options():
    with db_cursor(dictionary=True) as cursor:
        cursor.execute("SELECT code, name, college FROM program ORDER BY code")
        return _attach_display_names(cursor.fetchall())


def get_program(code):
    with db_cursor(dictionary=True) as cursor:
        cursor.execute("SELECT code, name, college FROM program WHERE code = %s", (code,))
        row = cursor.fetchone()
    if row:
        row["display_name"] = short_program_name(row["name"])
    return row


def add_program(data):
    cleaned = _validate_program_data(data)
    with db_cursor(write=True) as cursor:
        _ensure_college_exists(cursor, cleaned["college"])
        cursor.execute(
            "INSERT INTO program (code, name, college) VALUES (%s, %s, %s)",
            (cleaned["code"], cleaned["name"], cleaned["college"]),
        )


def update_program(code, data):
    cleaned = _validate_program_data(data)
    with db_cursor(write=True) as cursor:
        _ensure_college_exists(cursor, cleaned["college"])
        cursor.execute(
            "UPDATE program SET code = %s, name = %s, college = %s WHERE code = %s",
            (cleaned["code"], cleaned["name"], cleaned["college"], code),
        )


def delete_program(code):
    with db_cursor(write=True) as cursor:
        cursor.execute("DELETE FROM program WHERE code = %s", (code,))


def count_programs():
    with db_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM program")
        return cursor.fetchone()[0]
