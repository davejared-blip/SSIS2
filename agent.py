from models import student_model, program_model, college_model


def list_students(query):
    return student_model.list_students(query)


def get_student(student_id):
    return student_model.get_student(student_id)


def save_student(data, original_id=None):
    if original_id:
        return student_model.update_student(original_id, data)
    existing = student_model.get_student(data["id"])
    if existing:
        return student_model.update_student(data["id"], data)
    return student_model.add_student(data)


def delete_student(student_id):
    return student_model.delete_student(student_id)


def count_students():
    return student_model.count_students()


def top_program_counts(limit=5):
    return student_model.top_program_counts(limit)


def list_programs(query):
    return program_model.list_programs(query)


def list_program_options():
    return program_model.list_program_options()


def get_program(code):
    return program_model.get_program(code)


def save_program(data, original_code=None):
    if original_code:
        return program_model.update_program(original_code, data)
    existing = program_model.get_program(data["code"])
    if existing:
        return program_model.update_program(data["code"], data)
    return program_model.add_program(data)


def delete_program(code):
    return program_model.delete_program(code)


def count_programs():
    return program_model.count_programs()


def list_colleges(query):
    return college_model.list_colleges(query)


def list_college_options():
    return college_model.list_college_options()


def get_college(code):
    return college_model.get_college(code)


def save_college(data, original_code=None):
    if original_code:
        return college_model.update_college(original_code, data)
    existing = college_model.get_college(data["code"])
    if existing:
        return college_model.update_college(data["code"], data)
    return college_model.add_college(data)


def delete_college(code):
    return college_model.delete_college(code)


def count_colleges():
    return college_model.count_colleges()
