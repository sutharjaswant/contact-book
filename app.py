import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# -------------------
# Database Connection
# -------------------
def get_db_connection():
    conn = sqlite3.connect('contacts.db')
    conn.row_factory = sqlite3.Row
    return conn

# -------------------
# Initialize Database
# -------------------
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# -------------------
# Home + Add Contact + Search
# -------------------
@app.route("/", methods=['GET', 'POST'])
def index():
    conn = get_db_connection()

    # Add new contact
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        if name:
            conn.execute('INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)',
                         (name, phone, email))
            conn.commit()

    # Search functionality
    q = request.args.get('q', '')
    if q:
        contacts = conn.execute('SELECT * FROM contacts WHERE name LIKE ?', ('%' + q + '%',)).fetchall()
    else:
        contacts = conn.execute('SELECT * FROM contacts').fetchall()
    conn.close()

    return render_template('index.html', contacts=contacts, q=q)

# -------------------
# Delete Contact
# -------------------
@app.route("/delete/<int:id>", methods=['POST'])
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM contacts WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# -------------------
# Edit Contact
# -------------------
@app.route("/edit/<int:id>", methods=['GET', 'POST'])
def edit(id):
    conn = get_db_connection()
    contact = conn.execute('SELECT * FROM contacts WHERE id = ?', (id,)).fetchone()

    if not contact:
        conn.close()
        return "Contact not found", 404

    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        conn.execute('UPDATE contacts SET name = ?, phone = ?, email = ? WHERE id = ?',
                     (name, phone, email, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn.close()
    return render_template('edit.html', contact=contact)

# -------------------
if __name__ == "__main__":
    app.run(debug=True)
