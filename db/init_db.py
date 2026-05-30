import random
from datetime import date

from db.connection import get_db
from models.student_model import raw_year_level_from_id, resolve_status_and_year
from config import Config
import mysql.connector

COLLEGES = [
    ("CA", "College of Agriculture"),
    ("CASS", "College of Arts and Social Sciences"),
    ("CED", "College of Education"),
    ("CEIT", "College of Engineering and Information Technology"),
    ("CHEFS", "College of Human Ecology and Food Sciences"),
    ("CIT", "College of Industry and Technology"),
    ("CHS", "College of Health Sciences"),
    ("CBDEM", "College of Business, Development Economics and Management"),
    ("IMEAS", "Institute of Middle East and Asian Studies"),
    ("ISPEAR", "Institute of Physical Education and Recreation"),
    ("CSM", "College of Science and Mathematics"),
    ("CVM", "College of Veterinary Medicine")
]

PROGRAMS = [
    ("BSAGRI", "Bachelor of Science in Agriculture", "CA"),
    ("BSAGENT", "Bachelor of Science in Agriculture major in Entomology", "CA"),
    ("BSAGHORT", "Bachelor of Science in Agriculture major in Horticulture", "CA"),
    ("BSAGAS", "Bachelor of Science in Agriculture major in Animal Science", "CA"),
    ("BSAGSS", "Bachelor of Science in Agriculture major in Soil Science", "CA"),
    ("BSAGPP", "Bachelor of Science in Agriculture major in Plant Pathology", "CA"),
    ("BSAGRON", "Bachelor of Science in Agriculture major in Agronomy", "CA"),
    ("BSAGPB", "Bachelor of Science in Agriculture major in Plant Breeding", "CA"),
    ("BSFISH", "Bachelor of Science in Fisheries", "CA"),
    ("BSAGTECH", "Bachelor of Science in Agricultural Technology", "CA"),
    ("ABPSYCH", "Bachelor of Arts in Psychology", "CASS"),
    ("ABENGL", "Bachelor of Arts in English Language", "CASS"),
    ("ABPOLSCI", "Bachelor of Arts in Political Science", "CASS"),
    ("ABPHILO", "Bachelor of Arts in Philosophy (Pre-Law)", "CASS"),
    ("BSCRIM", "Bachelor of Science in Criminology", "CASS"),
    ("BEED", "Bachelor of Elementary Education", "CED"),
    ("BSEDENG", "Bachelor of Secondary Education major in English", "CED"),
    ("BSEDFIL", "Bachelor of Secondary Education major in Filipino", "CED"),
    ("BSEDSOC", "Bachelor of Secondary Education major in Social Studies", "CED"),
    ("BSEDSCIMATH", "Bachelor of Secondary Education major in Science Mathematics", "CED"),
    ("BSABE", "Bachelor of Science in Agricultural and Biosystems Engineering", "CEIT"),
    ("BSCE", "Bachelor of Science in Civil Engineering", "CEIT"),
    ("BSCPE", "Bachelor of Science in Computer Engineering", "CEIT"),
    ("BSCS", "Bachelor of Science in Computer Science", "CEIT"),
    ("BSECE", "Bachelor of Science in Electronics Engineering", "CEIT"),
    ("BSIS", "Bachelor of Science in Information Systems", "CEIT"),
    ("BLIS", "Bachelor of Library and Information Science", "CEIT"),
    ("BSFT", "Bachelor of Science in Food Technology", "CHEFS"),
    ("BSHM", "Bachelor of Science in Hospitality Management", "CHEFS"),
    ("BSND", "Bachelor of Science in Nutrition and Dietetics", "CHEFS"),
    ("BSTM", "Bachelor of Science in Tourism Management", "CHEFS"),
    ("BTVTEDAUTO", "Bachelor of Technical Vocational Teacher Education major in Automotive Technology", "CIT"),
    ("BTVTEDDRAFT", "Bachelor of Technical Vocational Teacher Education major in Drafting Technology", "CIT"),
    ("BTVTEDELEC", "Bachelor of Technical Vocational Teacher Education major in Electrical Technology", "CIT"),
    ("BTVTEDELEX", "Bachelor of Technical Vocational Teacher Education major in Electronics Technology", "CIT"),
    ("BSITAD", "Bachelor of Science in Industrial Technology major in Architectural Drafting Technology", "CIT"),
    ("BSITAUTO", "Bachelor of Science in Industrial Technology major in Automotive Technology", "CIT"),
    ("BSITELEX", "Bachelor of Science in Industrial Technology major in Electronics Technology", "CIT"),
    ("BSITELEC", "Bachelor of Science in Industrial Technology major in Electrical Technology", "CIT"),
    ("BSN", "Bachelor of Science in Nursing", "CHS"),
    ("BSA", "Bachelor of Science in Accountancy", "CBDEM"),
    ("BSMA", "Bachelor of Science in Management Accounting", "CBDEM"),
    ("BSBA", "Bachelor of Science in Business Administration", "CBDEM"),
    ("BSAE", "Bachelor of Science in Agricultural Economics", "CBDEM"),
    ("BPA", "Bachelor of Public Administration", "CBDEM"),
    ("BSIR", "Bachelor of Science in International Relations", "IMEAS"),
    ("BAIS", "Bachelor of Arts in Islamic Studies", "IMEAS"),
    ("BPED", "Bachelor of Physical Education", "ISPEAR"),
    ("BSESS-FSC", "Bachelor of Science in Exercise and Sports Sciences major in Fitness and Sports Coaching", "ISPEAR"),
    ("BSESS-FSM", "Bachelor of Science in Exercise and Sports Sciences major in Fitness and Sports Management", "ISPEAR"),
    ("BSCHEM", "Bachelor of Science in Chemistry", "CSM"),
    ("BSBIO", "Bachelor of Science in Biology", "CSM"),
    ("BSDEVCOM", "Bachelor of Science in Development Communication", "CSM"),
    ("BSAPMATH", "Bachelor of Science in Applied Mathematics", "CSM"),
    ("DVM", "Doctor of Veterinary Medicine", "CVM"),
    ("BSVT", "Bachelor of Science in Veterinary Technology", "CVM")
]

FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Cameron", "Sydney", "Casey", "Jamie",
    "Riley", "Avery", "Peyton", "Drew", "Blake", "Quinn", "Kendall", "Skyler",
    "Hayden", "Reese", "Devon", "Logan"
]

LAST_NAMES = [
    "Garcia", "Rodriguez", "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller",
    "Davis", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin"
]

GENDERS = ["Male", "Female"]


def create_database():
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD
    )
    cursor = connection.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
    cursor.close()
    connection.commit()
    connection.close()


def create_tables(reset=False):
    conn = get_db()
    cursor = conn.cursor()

    if reset:
        cursor.execute("DROP TABLE IF EXISTS student")
        cursor.execute("DROP TABLE IF EXISTS program")
        cursor.execute("DROP TABLE IF EXISTS college")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS college (
            code VARCHAR(8) PRIMARY KEY,
            name VARCHAR(120) NOT NULL
        ) ENGINE=InnoDB;
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS program (
            code VARCHAR(16) PRIMARY KEY,
            name VARCHAR(180) NOT NULL,
            college VARCHAR(8) NOT NULL,
            FOREIGN KEY (college) REFERENCES college(code)
                ON DELETE RESTRICT ON UPDATE CASCADE
        ) ENGINE=InnoDB;
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS student (
            id VARCHAR(9) PRIMARY KEY,
            firstname VARCHAR(80) NOT NULL,
            lastname VARCHAR(80) NOT NULL,
            course VARCHAR(16) NOT NULL,
            year TINYINT NOT NULL,
            status VARCHAR(16) NOT NULL DEFAULT 'Regular',
            gender VARCHAR(16) NOT NULL,
            FOREIGN KEY (course) REFERENCES program(code)
                ON DELETE RESTRICT ON UPDATE CASCADE
        ) ENGINE=InnoDB;
        """
    )

    if reset:
        cursor.execute("CREATE INDEX idx_college_name ON college(name)")
        cursor.execute("CREATE INDEX idx_program_name ON program(name)")
        cursor.execute("CREATE INDEX idx_program_college ON program(college)")
        cursor.execute("CREATE INDEX idx_student_firstname ON student(firstname)")
        cursor.execute("CREATE INDEX idx_student_lastname ON student(lastname)")
        cursor.execute("CREATE INDEX idx_student_course ON student(course)")
        cursor.execute("CREATE INDEX idx_student_year ON student(year)")
        cursor.execute("CREATE INDEX idx_student_status ON student(status)")

    conn.commit()
    cursor.close()
    conn.close()


def migrate_student_status(cursor):
    try:
        cursor.execute(
            "ALTER TABLE student ADD COLUMN status VARCHAR(16) NOT NULL DEFAULT 'Regular' AFTER year"
        )
    except mysql.connector.Error as exc:
        if exc.errno != 1060:
            raise
    cursor.execute("UPDATE student SET status = 'Irregular' WHERE year = 0 OR year > 4")
    cursor.execute(
        """
        UPDATE student
        SET year = GREATEST(1, year)
        WHERE year = 0
        """
    )


def seed_colleges():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT IGNORE INTO college (code, name) VALUES (%s, %s)",
        COLLEGES
    )
    conn.commit()
    cursor.close()
    conn.close()


def seed_programs():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT IGNORE INTO program (code, name, college) VALUES (%s, %s, %s)",
        PROGRAMS
    )
    conn.commit()
    cursor.close()
    conn.close()


def seed_students(count=5000):
    conn = get_db()
    cursor = conn.cursor()

    programs = [program[0] for program in PROGRAMS]
    current_year = date.today().year
    students = []
    for index in range(1, count + 1):
        enroll_year = random.randint(current_year - 8, current_year)
        student_id = f"{enroll_year}-{index:04d}"
        raw = raw_year_level_from_id(student_id, current_year)
        status = "Regular"
        if random.random() < 0.03:
            status = "Irregular"
        status, year = resolve_status_and_year(student_id, status, raw, current_year)
        program = random.choice(programs)
        students.append(
            (
                student_id,
                random.choice(FIRST_NAMES),
                random.choice(LAST_NAMES),
                program,
                year,
                status,
                random.choice(GENDERS),
            )
        )

    cursor.executemany(
        "INSERT IGNORE INTO student (id, firstname, lastname, course, year, status, gender) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        students,
    )
    conn.commit()
    cursor.close()
    conn.close()


def main(reset=False):
    print("Creating database and tables...")
    create_database()
    create_tables(reset=reset)
    conn = get_db()
    cursor = conn.cursor()
    migrate_student_status(cursor)
    conn.commit()
    cursor.close()
    conn.close()
    print("Seeding colleges and programs...")
    seed_colleges()
    seed_programs()
    print("Seeding students... this may take a moment")
    seed_students(5000)
    print("Database initialization complete.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Initialize the student database.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate tables before seeding (wipes existing data).",
    )
    args = parser.parse_args()
    main(reset=args.reset)
