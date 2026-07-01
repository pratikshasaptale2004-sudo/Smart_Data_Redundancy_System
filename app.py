from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Database initialize
def create_table():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            phone TEXT UNIQUE
        )
    ''')

    conn.commit()
    conn.close()

create_table()


@app.route('/', methods=['GET', 'POST'])
def home():

    message = ""

    # Add Data
    if request.method == "POST":

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? OR phone=?",
            (email, phone)
        )

        duplicate = cur.fetchone()

        if duplicate:
            message = "❌ Duplicate Data Found"

        else:
            cur.execute(
                "INSERT INTO users(name,email,phone) VALUES(?,?,?)",
                (name, email, phone)
            )

            conn.commit()

            message = "✅ Data Saved Successfully"

        conn.close()

    # Search Feature
    search = request.args.get('search')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if search:
        cur.execute(
            """
            SELECT * FROM users
            WHERE name LIKE ?
            OR email LIKE ?
            OR phone LIKE ?
            """,
            (
                f'%{search}%',
                f'%{search}%',
                f'%{search}%'
            )
        )
    else:
        cur.execute("SELECT * FROM users")

    records = cur.fetchall()

    # Total Records Counter
    cur.execute("SELECT COUNT(*) FROM users")
    total_records = cur.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        message=message,
        records=records,
        total_records=total_records
    )


# Delete Record Feature
@app.route('/delete/<int:id>')
def delete_record(id):

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM users WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('home'))


if __name__ == "__main__":
    app.run(debug=True)
    