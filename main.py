from fastapi import FastAPI
import json
from datetime import datetime
import threading

app = FastAPI()

DB_FILE = "database.json"
lock = threading.Lock()

# ------------------ Helper ------------------
def read_db():
    with lock:
        with open(DB_FILE, "r") as f:
            return json.load(f)

def write_db(data):
    with lock:
        with open(DB_FILE, "w") as f:
            json.dump(data, f, indent=4)

def response(success, message, data=None):
    return {
        "success": success,
        "message": message,
        "data": data
    }

# ------------------ Employees ------------------

@app.get("/api/employees")
def get_employees():
    db = read_db()
    return response(True, "All employees fetched", db["employees"])

@app.post("/api/employees")
def add_employee(emp: dict):
    db = read_db()
    emp["employeeId"] = len(db["employees"]) + 1
    db["employees"].append(emp)
    write_db(db)
    return response(True, "Employee added", emp)

# ------------------ Leave ------------------

@app.post("/api/leaves")
def apply_leave(leave: dict):
    db = read_db()

    start = datetime.strptime(leave["startDate"], "%Y-%m-%d")
    end = datetime.strptime(leave["endDate"], "%Y-%m-%d")

    total_days = (end - start).days + 1
    leave["totalDays"] = total_days
    leave["status"] = "Pending"
    leave["leaveId"] = len(db["leaves"]) + 1

    db["leaves"].append(leave)
    write_db(db)

    return response(True, "Leave applied", leave)

@app.get("/api/leaves/employee/{id}")
def get_leaves(id: int):
    db = read_db()
    leaves = [l for l in db["leaves"] if l["employeeId"] == id]
    return response(True, "Leaves fetched", leaves)

# ------------------ Balance ------------------

@app.get("/api/leavebalances/employee/{id}/year/{year}")
def get_balance(id: int, year: int):
    db = read_db()
    for b in db["balances"]:
        if b["employeeId"] == id and b["year"] == year:
            return response(True, "Balance found", b)

    return response(False, "No balance found")

# ------------------ Validation ------------------

@app.post("/api/validate")
def validate_leave(data: dict):
    db = read_db()

    emp_id = data["employeeId"]
    leave_type = data["leaveType"]
    days = data["days"]
    year = data["year"]

    for b in db["balances"]:
        if b["employeeId"] == emp_id and b["year"] == year:
            if b[leave_type] >= days:
                return response(True, "Enough balance")
            else:
                return response(False, "Not enough balance")

    return response(False, "Balance record not found")