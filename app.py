from flask import Flask, render_template, jsonify
import sqlite3
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "coffee.db")


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    if count == 0:
        coffees = [
            ("Espresso",),
            ("Cappuccino",),
            ("Latte",),
            ("Mocha",),
            ("Americano",),
            ("Cold Coffee",)
        ]

        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            coffees
        )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/items", methods=["GET"])
def get_items():
    conn = get_db()

    items = conn.execute("""
        SELECT id, name, votes
        FROM items
        ORDER BY votes DESC, id ASC
    """).fetchall()

    result = [dict(item) for item in items]

    conn.close()

    return jsonify(result)


@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db()

    try:
        cursor = conn.execute("""
            UPDATE items
            SET votes = votes + 1
            WHERE id = ?
        """, (item_id,))

        if cursor.rowcount == 0:
            conn.rollback()
            return jsonify({
                "error": "Coffee not found"
            }), 404

        conn.commit()

        item = conn.execute("""
            SELECT id, name, votes
            FROM items
            WHERE id = ?
        """, (item_id,)).fetchone()

        return jsonify(dict(item))

    except sqlite3.Error:
        conn.rollback()
        return jsonify({
            "error": "Database error"
        }), 500

    finally:
        conn.close()


if __name__ == "__main__":
    create_table()
    app.run(debug=True)