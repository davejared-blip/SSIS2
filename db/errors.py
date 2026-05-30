import mysql.connector


def friendly_db_error(exc):
    if isinstance(exc, ValueError):
        return exc
    if not isinstance(exc, mysql.connector.errors.IntegrityError):
        return exc

    errno = getattr(exc, "errno", None)
    if errno == 1062:
        return ValueError("A record with this code or ID already exists.")
    if errno == 1452:
        return ValueError("Invalid reference: the related college or program does not exist.")
    if errno == 1451:
        msg = str(getattr(exc, "msg", exc)).lower()
        if "student" in msg:
            return ValueError("Cannot delete program: students are still enrolled in it.")
        if "program" in msg:
            return ValueError("Cannot delete college: programs are still assigned to it.")
        return ValueError("Cannot delete: related records still exist.")
    return ValueError("Database constraint violation.")
