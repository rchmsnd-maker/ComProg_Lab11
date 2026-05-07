from flask import Flask, render_template, request, redirect, flash
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret"

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# DATABASE
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    display_name TEXT,
    image_filename TEXT
)
""")
conn.commit()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        name = request.form["display_name"]
        file = request.files["image"]

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            cursor.execute("""
            INSERT INTO users (display_name, image_filename)
            VALUES (?, ?)
            """, (name, filename))

            conn.commit()

            flash("Profile updated successfully!")

        return redirect("/")

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    return render_template("profile.html", users=users)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)