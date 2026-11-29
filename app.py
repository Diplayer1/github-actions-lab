import os
import time
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        port=os.environ.get('DB_PORT', '5432'),
        dbname=os.environ.get('DB_NAME', 'myapp'),
        user=os.environ.get('DB_USER', 'app_user'),
        password=os.environ.get('DB_PASSWORD', 'secret')
    )

def init_db():
    for _ in range(15):
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('CREATE TABLE IF NOT EXISTS items (id SERIAL PRIMARY KEY, name TEXT);')
            cur.execute('SELECT COUNT(*) FROM items;')
            if cur.fetchone()[0] == 0:
                cur.execute("INSERT INTO items (name) VALUES ('Item 1'), ('Item 2'), ('Item 3');")
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized successfully!")
            break
        except Exception as e:
            print("Waiting for DB...", e)
            time.sleep(2)

@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT name FROM items;')
    items = [row[0] for row in cur.fetchall()]
    cur.close()
    conn.close()
    return f"<h1>Items in DB:</h1><ul>{''.join(f'<li>{i}</li>' for i in items)}</ul>"

@app.route('/health')
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/api/data')
def api_data():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, name FROM items;')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{"id": r[0], "name": r[1]} for r in rows]), 200

@app.route('/api/items/count')
def items_count():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*) FROM items;')
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return str(count), 200

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('APP_PORT', 5000))
    app.run(host='0.0.0.0', port=port)
