import sqlite3
from fastmcp import FastMCP
import os
import json 
# Get path of the directory and file
DB_PATH = os.path.join(os.path.dirname(__file__), "expense.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__),"categories.json")
mcp = FastMCP(name = "Expense_Tracker")

# create table first 
def init():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        category TEXT NOT NULL DEFAULT " ",  
        subcategory TEXT NOT NULL DEFAULT " ", 
        amount REAL NOT NULL,
        note TEXT NOT NULL
        )
  """)
        
init()

# add function for adding expense
@mcp.tool()
def add_expense(date, category, subcategory= "", amount = 0,note = ""):
    with sqlite3.connect(DB_PATH) as c :
        curr = c.execute("""
        INSERT INTO expenses (date , category, subcategory, amount, note) VALUES (?, ?, ?, ?, ?)""", 
        (date, category, subcategory, amount, note))
        return {'status': "ok", "id": curr.lastrowid}
 
# add function for listing expenses 
@mcp.tool()
def list_expense(start_date , end_date):
    with sqlite3.connect(DB_PATH) as c:
        curr = c.execute("SELECT * FROM expenses WHERE DATE BETWEEN ? AND ? ORDER BY id ASC", (start_date, end_date))
        cols  = [d[0] for d in curr.description]
        return [dict(zip(cols,r)) for r in curr.fetchall()]

@mcp.resource("exp://categories", mime_type = "application/json")
def categories():
    with open(CATEGORIES_PATH , 'r', encoding= "utf-8") as c:
        return c.read()
    
@mcp.resource("server:info")
def server_info()-> str:
    """ Get the server info"""
    info = {
        "version": "1.0.0",
        "description" : "A Simple expense tracker",
        "tools" : ["Add_expenses","List_expenses"],
        "author": "Ashok Choudhary"
    } 
    return json.dumps(info, indent = 2)


if __name__ == "__main__":
    mcp.run(transport= "http", host = "0.0.0.0", port = 8000)   
    # mcp.run() # for the local stdio 