import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "expense_tracker_secret"


#DATABASE CONNECTION
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password="your password",
        database="expense_tracker"
    )


#LOGIN
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user"] = user[1]
            return redirect(url_for("home"))

        return "Invalid Email or Password"

    return render_template("login.html")


#SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Passwords do not match."

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        if cursor.fetchone():
            cursor.close()
            conn.close()
            return "Email already exists."

        cursor.execute(
            """
            INSERT INTO users(fullname,email,password)
            VALUES(%s,%s,%s)
            """,
            (fullname, email, password)
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect(url_for("login"))

    return render_template("signup.html")


#HOME
@app.route("/home")
def home():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("index.html")


#ABOUT
@app.route("/about")
def about():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("about.html")


#CONTACT
@app.route("/contact")
def contact():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("contact.html")


#ADD EXPENSE
@app.route("/add-expense", methods=["GET", "POST"])
def add_expense():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO expenses(amount,category,description,expense_date)
            VALUES(%s,%s,%s,%s)
            """,
            (amount, category, description, date)
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect(url_for("expenses"))

    return render_template("add_expense.html")


#VIEW EXPENSES 
@app.route("/expenses")
def expenses():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id,amount,category,description,expense_date
        FROM expenses
        ORDER BY id DESC
    """)

    expenses = cursor.fetchall()

    cursor.execute("""
        SELECT
        DATE_FORMAT(expense_date,'%Y-%m') AS month,
        SUM(amount)
        FROM expenses
        GROUP BY DATE_FORMAT(expense_date,'%Y-%m')
        ORDER BY month DESC
    """)

    monthly_data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "expenses.html",
        expenses=expenses,
        monthly_data=monthly_data
    )


#EDIT EXPENSE
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        cursor.execute("""
            UPDATE expenses
            SET amount=%s,
                category=%s,
                description=%s,
                expense_date=%s
            WHERE id=%s
        """, (amount, category, description, date, id))

        conn.commit()

        cursor.close()
        conn.close()

        return redirect(url_for("expenses"))

    cursor.execute("""
        SELECT id,amount,category,description,expense_date
        FROM expenses
        WHERE id=%s
    """, (id,))

    expense = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_expense.html", expense=expense)


#DELETE EXPENSE
@app.route("/delete/<int:id>")
def delete(id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id=%s",
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for("expenses"))


#LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


#RUN 
if __name__ == "__main__":
    app.run(debug=True)