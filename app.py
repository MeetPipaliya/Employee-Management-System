
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "employee-management-secret-key"

DATABASE = "database.db"


# Database connection
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# Create database table
def initialize_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL,
            salary REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# Display all employees
@app.route("/")
def index():
    connection = get_db_connection()

    employees = connection.execute(
        "SELECT * FROM employees ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template(
        "index.html",
        employees=employees
    )


# Register employee
@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        department = request.form["department"].strip()
        designation = request.form["designation"].strip()
        salary = request.form["salary"].strip()

        if not all([
            name, email, phone, department,
            designation, salary
        ]):
            flash("All fields are required.", "danger")
            return redirect(url_for("add_employee"))

        try:
            salary = float(salary)

            if salary < 0:
                raise ValueError

            connection = get_db_connection()

            connection.execute("""
                INSERT INTO employees
                (name, email, phone, department, designation, salary)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name, email, phone,
                department, designation, salary
            ))

            connection.commit()
            connection.close()

            flash("Employee registered successfully!", "success")
            return redirect(url_for("index"))

        except sqlite3.IntegrityError:
            flash("Email address already exists.", "danger")

        except ValueError:
            flash("Please enter a valid salary.", "danger")

        return redirect(url_for("add_employee"))

    return render_template("add_employee.html")


# Update employee
@app.route("/edit/<int:employee_id>", methods=["GET", "POST"])
def edit_employee(employee_id):

    connection = get_db_connection()

    employee = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (employee_id,)
    ).fetchone()

    if employee is None:
        connection.close()
        flash("Employee not found.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        department = request.form["department"].strip()
        designation = request.form["designation"].strip()
        salary = request.form["salary"].strip()

        if not all([
            name, email, phone, department,
            designation, salary
        ]):
            connection.close()
            flash("All fields are required.", "danger")
            return redirect(
                url_for("edit_employee", employee_id=employee_id)
            )

        try:
            salary = float(salary)

            if salary < 0:
                raise ValueError

            connection.execute("""
                UPDATE employees
                SET name = ?, email = ?, phone = ?,
                    department = ?, designation = ?, salary = ?
                WHERE id = ?
            """, (
                name, email, phone, department,
                designation, salary, employee_id
            ))

            connection.commit()
            connection.close()

            flash("Employee updated successfully!", "success")
            return redirect(url_for("index"))

        except sqlite3.IntegrityError:
            connection.close()
            flash("Email address already exists.", "danger")

        except ValueError:
            connection.close()
            flash("Please enter a valid salary.", "danger")

        return redirect(
            url_for("edit_employee", employee_id=employee_id)
        )

    connection.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# Delete employee
@app.route("/delete/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):

    connection = get_db_connection()

    connection.execute(
        "DELETE FROM employees WHERE id = ?",
        (employee_id,)
    )

    connection.commit()
    connection.close()

    flash("Employee deleted successfully!", "success")

    return redirect(url_for("index"))


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
