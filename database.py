from pymongo import MongoClient

client = MongoClient("mongodb+srv://annahere04_db_user:Anna2006@cluster0.ijj8koq.mongodb.net/?appName=Cluster0")

db = client["expense_tracker"]

users = db["users"]
expenses = db["expenses"]
budgets = db["budgets"]