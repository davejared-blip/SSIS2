# Student Management System

Tkinter desktop app backed by MySQL for managing students, programs, and colleges.

## Setup

1. Create a `.env` file beside `main.py`:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=student_app
```

2. Install dependencies in your virtual environment:

```bash
pip install mysql-connector-python python-dotenv
```

3. Initialize the database:

```bash
python db/init_db.py --reset
```

First run (or full rebuild): `--reset` drops and recreates tables, then seeds colleges, 30+ programs, and 5,000 students.

Re-seed without wiping data:

```bash
python db/init_db.py
```

4. Run the app:

```bash
python main.py
```

## Notes

- `db/init_db.py --reset` drops and recreates tables; without `--reset`, existing data is kept (`INSERT IGNORE` seed).
- Student IDs must follow the `YYYY-NNNN` format.
