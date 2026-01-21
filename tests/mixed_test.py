# ============================
# MIXED ALL-IN-ONE TEST SCRIPT
# For Static + Dynamic Analysis
# ============================

import sqlite3
import time

# --- 1. SECURITY VULNERABILITY (SQL Injection) ---
def get_user(username):
    query = "SELECT * FROM users WHERE name = '" + username + "'"   # SQL Injection
    conn = sqlite3.connect("db.sqlite")
    cur = conn.cursor()
    return cur.execute(query).fetchall()

# --- 2. NULL POINTER RISK ---
def get_mail_domain(user):
    return user.email.split("@")[1]  # user may be None → NPE

# --- 3. TYPE ERROR ---
def total_price(price: int, tax: int):
    return price + "10"   # mixing int + str

# --- 4. MUTABLE DEFAULT ARGUMENT ---
def add_tag(tags=[]):
    tags.append("A")
    return tags

# --- 5. RESOURCE LEAK (Missing Context Manager) ---
def read_file(path):
    f = open(path, "r")    # should use 'with'
    data = f.read()
    return data

# --- 6. BARE EXCEPT ---
def safe_div(a, b):
    try:
        return a / b
    except:
        return 0     # hides all errors

# --- 7. UNUSED VARIABLE ---
def compute():
    temp = 100  # unused
    return 5

# --- 8. PERFORMANCE ISSUE (bad string concatenation in loop) ---
def build_text():
    s = ""
    for i in range(20000):
        s += str(i)   # inefficient
    return s

# --- 9. DEPRECATED API ---
def old_clock():
    return time.clock()  # deprecated

# --- 10. CODE QUALITY ISSUE (overly long function) ---
def long_function():
    x = 0
    for i in range(200):
        x += i
        # imagine 150 more lines here...
    return x

# --- 11. SYNTAX ERROR ---
def greet()
    print("Hello")   # missing colon above

# --- 12. WRONG INDENTATION ---
def bad_indent():
print("Bad Indent")   # should be indented

# --- 13. UNTERMINATED STRING ---
msg = "Hello world

# --- 14. INVALID FUNCTION NAME ---
def 123abc():
    return 1

