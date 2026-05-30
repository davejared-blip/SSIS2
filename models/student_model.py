import re
from datetime import date

from db.connection import db_cursor
from models.program_model import short_program_name

STUDENT_SORT_FIELDS = {
    "id": "student.id",
    "firstname": "student.firstname",
    "lastname": "student.lastname",
    "course": "student.course",
    "year": "student.year",
    "status": "student.status",
    "gender": "student.gender",
    "program": "program.name",
    "college": "college.name"
}

DEFAULT_PAGE_SIZE = 20
STUDENT_ID_PATTERN = re.compile(r"^\d{4}-\d{4}$")
VALID_GENDERS = {"Male", "Female"}
VALID_STATUSES = {"Regular", "Irregular"}
MAX_REGULAR_YEAR = 4


def enrollment_year_from_id(student_id):
    if not STUDENT_ID_PATTERN.match(str(student_id or "")):
        return None
    return int(str(student_id)[:4])


def raw_year_level_from_id(student_id, as_of_year=None):
    enrolled = enrollment_year_from_id(student_id)
    if enrolled is None:
        return None
    as_of_year = as_of_year or date.today().year
    return as_of_year - enrolled + 1


def compute_year_from_id(student_id, as_of_year=None):
    """Capped year level for regular students (1–4)."""
    raw = raw_year_level_from_id(student_id, as_of_year)
    if raw is None:
        return None
    return min(MAX_REGULAR_YEAR, max(1, raw))


def _parse_status(value):
    status = str(value or "").strip().title()
    if status not in VALID_STATUSES:
        raise ValueError("Status must be Regular or Irregular.")
    return status


def _parse_year_value(value):
    try:
        year = int(value)
    except (TypeError, ValueError):
        raise ValueError("Year must be a number.")
    if year < 1:
        raise ValueError("Year must be at least 1.")
    return year


def resolve_status_and_year(student_id, status, year=None, as_of_year=None):
    """Apply regular cap (max year 4); past that → Irregular automatically."""
    raw = raw_year_level_from_id(student_id, as_of_year)
    if raw is None:
        raise ValueError("Student ID must use the format YYYY-NNNN.")
    status = _parse_status(status)
    if status == "Regular":
        if raw > MAX_REGULAR_YEAR:
            return "Irregular", raw
        resolved = year if year is not None else raw
        return "Regular", max(1, min(MAX_REGULAR_YEAR, int(resolved)))
    resolved = year if year is not None else max(1, raw)
    return "Irregular", max(1, int(resolved))


def _normalize_sort(sort_by):
    return STUDENT_SORT_FIELDS.get(sort_by, "student.id")


def _positive_int(value, default):
    try:
        return max(int(value), 1)
    except (TypeError, ValueError):
        return default


def _validate_student_id(student_id):
    if not STUDENT_ID_PATTERN.match(str(student_id or "")):
        raise ValueError("Student ID must use the format YYYY-NNNN.")


def _validate_student_data(data):
    _validate_student_id(data.get("id"))

    firstname = data.get("firstname", "").strip()
    lastname = data.get("lastname", "").strip()
    course_value = (data.get("course") or data.get("program") or "").strip()
    gender = data.get("gender", "").strip()

    if not firstname or not lastname or not course_value:
        raise ValueError("First name, last name, and program are required.")

    student_id = data["id"].strip()
    status_input = data.get("status", "Regular")
    year_input = _parse_year_value(data.get("year")) if str(data.get("year", "")).strip().isdigit() else None
    status, year = resolve_status_and_year(student_id, status_input, year_input)

    if gender not in VALID_GENDERS:
        raise ValueError("Gender must be Male or Female.")

    return {
        "id": student_id,
        "firstname": firstname,
        "lastname": lastname,
        "course": course_value,
        "year": year,
        "status": status,
        "gender": gender,
    }


def list_students(query):
    search = query.get("search", "").strip()
    first_name = query.get("first_name", "").strip()
    last_name = query.get("last_name", "").strip()
    college = query.get("college", "").strip()
    program = query.get("program", "").strip()
    sort_by = _normalize_sort(query.get("sort_by", "id"))
    sort_dir = query.get("sort_dir", "asc").lower()
    if sort_dir not in ("asc", "desc"):
        sort_dir = "asc"

    page = _positive_int(query.get("page", 1), 1)
    page_size = _positive_int(query.get("page_size", DEFAULT_PAGE_SIZE), DEFAULT_PAGE_SIZE)
    offset = (page - 1) * page_size

    where_clauses = []
    params = []
    if search:
        where_clauses.append(
            "(student.id LIKE %s OR student.firstname LIKE %s OR student.lastname LIKE %s OR student.course LIKE %s OR program.name LIKE %s)"
        )
        search_param = f"%{search}%"
        params.extend([search_param] * 5)
    if first_name:
        where_clauses.append("student.firstname LIKE %s")
        params.append(f"%{first_name}%")
    if last_name:
        where_clauses.append("student.lastname LIKE %s")
        params.append(f"%{last_name}%")
    if college:
        where_clauses.append("program.college = %s")
        params.append(college)
    if program:
        where_clauses.append("student.course = %s")
        params.append(program)

    where_clause = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    count_sql = f"SELECT COUNT(*) FROM student LEFT JOIN program ON student.course = program.code LEFT JOIN college ON program.college = college.code {where_clause}"
    select_sql = f"""
        SELECT student.id,
               student.firstname,
               student.lastname,
               student.course,
               student.year,
               student.status,
               student.gender,
               program.code AS program_code,
               program.name AS program_name,
               college.name AS college_name
        FROM student
        LEFT JOIN program ON student.course = program.code
        LEFT JOIN college ON program.college = college.code
        {where_clause}
        ORDER BY {sort_by} {sort_dir}
        LIMIT %s OFFSET %s
    """

    with db_cursor(dictionary=True) as cursor:
        cursor.execute(count_sql, params)
        total = cursor.fetchone()["COUNT(*)"]
        cursor.execute(select_sql, params + [page_size, offset])
        rows = cursor.fetchall()

    for row in rows:
        row["program_display_name"] = short_program_name(row["program_name"]) if row.get("program_name") else row.get("program_code", "")
        status, year = resolve_status_and_year(row["id"], row.get("status") or "Regular", row["year"])
        row["status"] = status
        row["year"] = year
        row["year_display"] = str(year)
    return {"rows": rows, "total": total}


def fetch_students(query):
    return list_students(query)["rows"]


def get_student(student_id):
    with db_cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT id, firstname, lastname, course, year, status, gender FROM student WHERE id = %s",
            (student_id,),
        )
        row = cursor.fetchone()
    if not row:
        return None
    status, year = resolve_status_and_year(row["id"], row.get("status") or "Regular", row["year"])
    row["status"] = status
    row["year"] = year
    return row


def _ensure_program_exists(cursor, code):
    cursor.execute("SELECT 1 FROM program WHERE code = %s", (code,))
    if not cursor.fetchone():
        raise ValueError(f"Program '{code}' does not exist.")


def add_student(data):
    cleaned = _validate_student_data(data)
    with db_cursor(write=True) as cursor:
        _ensure_program_exists(cursor, cleaned["course"])
        cursor.execute(
            "INSERT INTO student (id, firstname, lastname, course, year, status, gender) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (
                cleaned["id"],
                cleaned["firstname"],
                cleaned["lastname"],
                cleaned["course"],
                cleaned["year"],
                cleaned["status"],
                cleaned["gender"],
            ),
        )


def update_student(original_id, data):
    _validate_student_id(original_id)
    cleaned = _validate_student_data(data)
    new_id = cleaned["id"]
    if new_id != original_id:
        existing = get_student(new_id)
        if existing:
            raise ValueError("A student with this ID already exists.")
    with db_cursor(write=True) as cursor:
        _ensure_program_exists(cursor, cleaned["course"])
        cursor.execute(
            "UPDATE student SET id = %s, firstname = %s, lastname = %s, course = %s, year = %s, status = %s, gender = %s WHERE id = %s",
            (
                new_id,
                cleaned["firstname"],
                cleaned["lastname"],
                cleaned["course"],
                cleaned["year"],
                cleaned["status"],
                cleaned["gender"],
                original_id,
            ),
        )


def delete_student(student_id):
    with db_cursor(write=True) as cursor:
        cursor.execute("DELETE FROM student WHERE id = %s", (student_id,))


def count_students():
    with db_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM student")
        return cursor.fetchone()[0]


def top_program_counts(limit=5):
    with db_cursor(dictionary=True) as cursor:
        cursor.execute(
            "SELECT program.code, program.name, COUNT(student.id) AS student_count"
            " FROM student"
            " LEFT JOIN program ON student.course = program.code"
            " GROUP BY program.code, program.name"
            " ORDER BY student_count DESC"
            " LIMIT %s",
            (limit,),
        )
        rows = cursor.fetchall()
    for row in rows:
        row["display_name"] = short_program_name(row["name"]) if row.get("name") else row.get("code", "")
    return rows
