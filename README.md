# Literature & Publishing Management System

An interactive web application built with **Python**, **Streamlit**, and **DB-API** for managing book records in the Literature & Publishing domain. It integrates both **SQLite** and **MySQL** databases to perform Create, Read, Update, and Delete (CRUD) operations through a web interface.

**Live Application URL:** `[<paste-your-streamlit-cloud-url-here>](https://literature-publishing-management-system.streamlit.app/)`

---

## Features
* **Dual Database Support:** Switch between **SQLite** (`publishing_lab9.db`) and **MySQL** (`publishing_lab9`) from the UI.
* **Create:** Insert new book records using a validated Streamlit form.
* **Read:** View all records in an interactive table, filter by minimum rating, and search by title or author.
* **Update:** Select an existing book by `book_id`, load its details into an editable form, and save updates.
* **Delete:** Remove a record by `book_id` with a confirmation checkbox.
* **Security & Reliability:** Uses parameterized SQL queries (`?` for SQLite, `%s` for MySQL), transaction handling (`commit()` / `rollback()`), and proper cursor/connection closure.

---

## Database Schema
Both SQLite and MySQL use the `books` table:

| Column | SQLite Type | MySQL Type | Constraints |
| :--- | :--- | :--- | :--- |
| `book_id` | `INTEGER` | `INT` | `PRIMARY KEY` |
| `title` | `TEXT` | `VARCHAR(100)` | `NOT NULL` |
| `author` | `TEXT` | `VARCHAR(100)` | `NOT NULL` |
| `rating` | `REAL` | `FLOAT` | — |
| `pages` | `INTEGER` | `INT` | — |

---

## Project Structure
```text
├── lab10_app.py        # Main Streamlit web app with DB-API CRUD functions
├── publishing_lab9.db  # SQLite database file
├── requirements.txt    # Required Python packages
└── README.md           # Documentation and setup instructions

Setup Instructions
Prerequisites
Python 3.9 or higher installed on your system

MySQL Server installed and running (only required if using the MySQL mode)

Git (optional, for cloning the repository)

Step 1: Clone the Repository
Open your terminal or command prompt and run:

Bash
git clone <your-github-repo-url>
cd <your-repo-folder>
Step 2: Create a Virtual Environment (Optional but Recommended)
Bash
python -m venv venv
Activate it:

Windows:

Bash
venv\Scripts\activate
macOS / Linux:

Bash
source venv/bin/activate
Step 3: Install Required Dependencies
Bash
pip install -r requirements.txt
This installs streamlit, pandas, and mysql-connector-python (sqlite3 is included with Python by default).

Step 4: Database Setup
Option A: SQLite (Default — No Extra Setup Needed)
Ensure publishing_lab9.db is in the same folder as lab10_app.py.

If the file is missing, the application automatically creates publishing_lab9.db and the books table on startup.

Option B: MySQL (Local Server)
Start your local MySQL server.

Open MySQL Workbench or the MySQL command line and create the database:

SQL
CREATE DATABASE IF NOT EXISTS publishing_lab9;
Open lab10_app.py and verify the credentials inside get_connection() match your local MySQL setup:

Python
host="localhost",
user="YOUR_USERNAME",
password="YOUR_PASSWORD",
database="publishing_lab9"
Step 5: Run the Streamlit Application
Bash
streamlit run lab10_app.py
The application will launch in your default browser at http://localhost:8501.
```
