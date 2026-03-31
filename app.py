from flask import Flask, render_template, request, redirect, session, flash
from datetime import datetime
from bson.objectid import ObjectId
import re

# 🔥 Import database
from database import users, expenses, budgets

app = Flask(__name__)
app.secret_key = "secret123"

# SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        users.insert_one({
            "username": request.form["username"],
            "password": request.form["password"],
            "name": request.form["name"],
            "age": request.form["age"]
        })
        return redirect("/login")
    return render_template("signup.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = users.find_one({
            "username": request.form["username"],
            "password": request.form["password"]
        })
        if user:
            session["user"] = user["username"]
            session["name"] = user["name"]
            return redirect("/")
        flash("Invalid login")
    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# DASHBOARD
@app.route("/", methods=["GET", "POST"])
def index():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        expenses.insert_one({
            "title": request.form["title"],
            "amount": float(request.form["amount"]),
            "category": request.form["category"],
            "user": session["user"],
            "date": datetime.now()
        })

    user_expenses = list(expenses.find({"user": session["user"]}))

    now = datetime.now()
    monthly = [e for e in user_expenses if e["date"].month == now.month]

    total = sum(e["amount"] for e in user_expenses)
    monthly_total = sum(e["amount"] for e in monthly)

    # Budget
    budget = budgets.find_one({"user": session["user"]})
    budget_amount = budget["amount"] if budget else 0

    if monthly_total > budget_amount and budget_amount != 0:
        flash("⚠️ Budget exceeded!")

    # Summary
    summary = {}
    for e in monthly:
        summary[e["category"]] = summary.get(e["category"], 0) + e["amount"]

    labels = list(summary.keys())
    values = list(summary.values())

    # Insight
    insight = ""
    if summary:
        top = max(summary, key=summary.get)
        insight = f"You spend most on {top}"

    # Smart suggestion
    suggestion = ""
    if summary:
        top = max(summary, key=summary.get)
        amt = summary[top]

        if amt > 1000:
            suggestion = f"⚠️ You are overspending on {top}"
        elif amt > 500:
            suggestion = f"⚡ Moderate spending on {top}"
        else:
            suggestion = "✅ Spending looks balanced"

    return render_template("index.html",
                           expenses=user_expenses,
                           total=total,
                           monthly_total=monthly_total,
                           labels=labels,
                           values=values,
                           name=session.get("name"),
                           insight=insight,
                           suggestion=suggestion,
                           budget=budget_amount)


# SET BUDGET
@app.route("/set_budget", methods=["POST"])
def set_budget():
    budgets.update_one(
        {"user": session["user"]},
        {"$set": {"amount": float(request.form["budget"])}},
        upsert=True
    )
    return redirect("/")


# DELETE
@app.route("/delete/<id>")
def delete(id):
    expenses.delete_one({"_id": ObjectId(id)})
    return redirect("/")


# EDIT
@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):
    exp = expenses.find_one({"_id": ObjectId(id)})

    if request.method == "POST":
        expenses.update_one(
            {"_id": ObjectId(id)},
            {"$set": {
                "title": request.form["title"],
                "amount": float(request.form["amount"]),
                "category": request.form["category"]
            }}
        )
        return redirect("/")

    return render_template("edit.html", exp=exp)


# REPORTS
@app.route("/reports")
def reports():
    user_expenses = list(expenses.find({"user": session["user"]}))

    summary = {}
    for e in user_expenses:
        summary[e["category"]] = summary.get(e["category"], 0) + e["amount"]

    return render_template("reports.html",
                           labels=list(summary.keys()),
                           values=list(summary.values()))


app.run(debug=True)