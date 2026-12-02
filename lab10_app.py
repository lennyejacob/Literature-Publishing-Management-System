import sqlite3
import mysql.connector
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Publishing Management System", layout="centered")

# ==========================================
# 1. Database Connectivity & Helper Functions
# ==========================================
def get_connection(db_type):
    if db_type == "SQLite":
        return sqlite3.connect("publishing_lab9.db")
    else:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",  # Same password from Lab 9
            database="publishing_lab9"
        )
        return conn

def init_db(db_type):
    # MySQL: create the database first if it does not exist yet
    if db_type == "MySQL":
        server_conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root"
        )
        server_cursor = server_conn.cursor()
        try:
            server_cursor.execute("CREATE DATABASE IF NOT EXISTS publishing_lab9")
            server_conn.commit()
        finally:
            server_cursor.close()
            server_conn.close()

    conn = get_connection(db_type)
    cursor = conn.cursor()
    try:
        if db_type == "SQLite":
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    book_id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    rating REAL,
                    pages INTEGER
                )
            """)
        else:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    book_id INT PRIMARY KEY,
                    title VARCHAR(100) NOT NULL,
                    author VARCHAR(100) NOT NULL,
                    rating FLOAT,
                    pages INT
                )
            """)
        conn.commit()
    finally:
        cursor.close()
        conn.close()

# ==========================================
# 2. CRUD Functions (Parameterized Queries)
# ==========================================
def book_exists(db_type, book_id):
    conn = get_connection(db_type)
    cursor = conn.cursor()
    ph = "?" if db_type == "SQLite" else "%s"
    try:
        cursor.execute(f"SELECT book_id FROM books WHERE book_id = {ph}", (book_id,))
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        conn.close()

def create_book(db_type, book_id, title, author, rating, pages):
    conn = get_connection(db_type)
    cursor = conn.cursor()
    ph = "?" if db_type == "SQLite" else "%s"
    try:
        query = f"INSERT INTO books (book_id, title, author, rating, pages) VALUES ({ph}, {ph}, {ph}, {ph}, {ph})"
        cursor.execute(query, (book_id, title, author, rating, pages))
        conn.commit()
        return True, f"Book '{title}' (ID: {book_id}) inserted successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Insert failed: {e}"
    finally:
        cursor.close()
        conn.close()

def read_books(db_type, min_rating=0.0, search_text=""):
    conn = get_connection(db_type)
    cursor = conn.cursor()
    ph = "?" if db_type == "SQLite" else "%s"
    try:
        query = f"SELECT book_id, title, author, rating, pages FROM books WHERE rating >= {ph} AND (title LIKE {ph} OR author LIKE {ph})"
        like_term = f"%{search_text}%"
        cursor.execute(query, (min_rating, like_term, like_term))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def update_book(db_type, book_id, title, author, rating, pages):
    conn = get_connection(db_type)
    cursor = conn.cursor()
    ph = "?" if db_type == "SQLite" else "%s"
    try:
        query = f"UPDATE books SET title = {ph}, author = {ph}, rating = {ph}, pages = {ph} WHERE book_id = {ph}"
        cursor.execute(query, (title, author, rating, pages, book_id))
        conn.commit()
        return True, f"Book ID {book_id} updated successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Update failed: {e}"
    finally:
        cursor.close()
        conn.close()

def delete_book(db_type, book_id):
    conn = get_connection(db_type)
    cursor = conn.cursor()
    ph = "?" if db_type == "SQLite" else "%s"
    try:
        query = f"DELETE FROM books WHERE book_id = {ph}"
        cursor.execute(query, (book_id,))
        conn.commit()
        return True, f"Book ID {book_id} deleted successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Delete failed: {e}"
    finally:
        cursor.close()
        conn.close()

# ==========================================
# 3. Streamlit User Interface
# ==========================================
st.title("Literature & Publishing Management System")
st.caption("Lab 10: Interactive CRUD Web Application with SQLite & MySQL")

# Database Selection & Connection Status
col1, col2 = st.columns([2, 1])
with col1:
    db_choice = st.selectbox("Select Database", ["SQLite", "MySQL"])
with col2:
    try:
        init_db(db_choice)
        st.success(f"Connected ({db_choice})")
        connected = True
    except Exception as e:
        st.error(f"Connection Failed: {e}")
        connected = False

if connected:
    tab_create, tab_read, tab_update, tab_delete = st.tabs(["Create", "Read", "Update", "Delete"])

    # --- CREATE ---
    with tab_create:
        st.subheader("Add New Book")
        with st.form("create_form", clear_on_submit=True):
            book_id = st.number_input("Book ID", min_value=1, step=1)
            title = st.text_input("Book Title")
            author = st.text_input("Author Name")
            rating = st.slider("Average Rating", 0.0, 5.0, 4.0, 0.1)
            pages = st.number_input("Number of Pages", min_value=1, step=1, value=250)
            submitted = st.form_submit_button("Insert Record")

            if submitted:
                if not title.strip() or not author.strip():
                    st.error("Title and Author cannot be empty.")
                elif book_exists(db_choice, int(book_id)):
                    st.error(f"Book ID {int(book_id)} already exists. Please use a different ID.")
                else:
                    ok, msg = create_book(db_choice, int(book_id), title.strip(), author.strip(), float(rating), int(pages))
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    # --- READ ---
    with tab_read:
        st.subheader("View & Search Books")
        c1, c2 = st.columns(2)
        with c1:
            search_text = st.text_input("Search by Title or Author", placeholder="e.g., Dune or Orwell")
        with c2:
            min_rating = st.slider("Minimum Rating Filter", 0.0, 5.0, 0.0, 0.1)

        rows = read_books(db_choice, min_rating, search_text.strip())
        if rows:
            df = pd.DataFrame(rows, columns=["Book ID", "Title", "Author", "Rating", "Pages"])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.warning("No matching book records found.")

    # --- UPDATE ---
    with tab_update:
        st.subheader("Update Existing Book")
        all_rows = read_books(db_choice)
        if not all_rows:
            st.info("No books available to update.")
        else:
            book_map = {row[0]: row for row in all_rows}
            selected_id = st.selectbox("Select Book ID to Update", list(book_map.keys()))
            current = book_map[selected_id]

            with st.form("update_form"):
                new_title = st.text_input("Title", value=current[1])
                new_author = st.text_input("Author", value=current[2])
                # "or 0" / "or 1" handles NULL (None) values from the database
                new_rating = st.slider("Rating", 0.0, 5.0, float(current[3] or 0), 0.1)
                new_pages = st.number_input("Pages", min_value=1, step=1, value=int(current[4] or 1))
                update_btn = st.form_submit_button("Update Record")

                if update_btn:
                    if not new_title.strip() or not new_author.strip():
                        st.error("Title and Author cannot be empty.")
                    else:
                        ok, msg = update_book(db_choice, selected_id, new_title.strip(), new_author.strip(), float(new_rating), int(new_pages))
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

    # --- DELETE ---
    with tab_delete:
        st.subheader("Delete Book Record")
        all_rows = read_books(db_choice)
        if not all_rows:
            st.info("No books available to delete.")
        else:
            book_map = {row[0]: row for row in all_rows}
            del_id = st.selectbox("Select Book ID to Delete", list(book_map.keys()))
            target = book_map[del_id]
            st.write(f"**Selected Book:** {target[1]} by {target[2]} (Rating: {target[3]}, Pages: {target[4]})")

            confirm = st.checkbox("I confirm I want to permanently delete this record.")
            if st.button("Delete Record", type="primary"):
                if not confirm:
                    st.warning("Please check the confirmation box first.")
                else:
                    ok, msg = delete_book(db_choice, del_id)
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)