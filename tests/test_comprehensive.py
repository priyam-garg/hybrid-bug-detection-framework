# 1. Security Vulnerability - SQL Injection
import sqlite3

def get_user(name):
    query = "SELECT * FROM users WHERE username = '" + name + "'"  # vulnerable
    conn = sqlite3.connect("db.sqlite")
    cur = conn.cursor()
    return cur.execute(query).fetchall()

# 2. Code Quality Issue - Long Function
def process_data(data):
    result = 0
    for _ in range(200):  # oversized function
        result += 1
        # imagine 150 more lines...
    return result

# 3. Null Pointer Risk
def get_domain(user):
    return user.email.split("@")[1]    # user may be None

# 4. Type Error
def add(a: int, b: int) -> int:
    return a + "5"    # mixing int + str

# 5. Resource Leak - Missing Context Manager
def read_file(path):
    f = open(path, "r")   # missing with-statement
    data = f.read()
    return data

# 6. Bare Except - Bad Practice
def load_settings(path):
    try:
        return open(path).read()
    except:       # catches everything
        return None

# 7. Mutable Default Argument
def add_item(items=[]):
    items.append("x")
    return items

# 8. Unused Variable
def compute():
    temp = 10      # never used
    return 5

# 9. Performance Issue - Heavy Loop + Inefficient Operation
def build_string():
    s = ""
    for i in range(10000):
        s += str(i)    # inefficient string concat in loop
    return s

# 10. Deprecated API Usage
import time

def old_func():
    return time.clock()    # deprecated since Python 3.8
