# Comprehensive Test File for Static Analysis

# 🔴 1. Syntax Errors (FATAL)

# A. Missing colon after function definition
def greet()
    print("Hello")

# B. Indentation error
def bad_indent():
print("Bad Indent")

# C. Unterminated string literal
msg = "Hello world

# D. Invalid function name
def 123abc():
    return 1

# 🟠 2. Security Vulnerabilities
# SQL Injection Risk
def get_user(username):
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    return query

# 🟡 3. Null Pointer / Attribute Error Risk
def get_domain(user):
    return user.email.split("@")[1]  # user may be None

# 🟣 4. Type Error (Type Mismatch)
def add_price(price):
    return price + "10"  # int + str

# 🔵 5. Mutable Default Argument
def add_tag(tags=[]):
    tags.append("new")
    return tags

# 🟠 6. Resource Leak / No Context Manager
def read_file(path):
    f = open(path, "r")
    data = f.read()
    return data

# 🔴 7. Bare Except Block
def risky_function():
    try:
        result = 1 / 0
    except:
        return None

# 🟡 8. Unused Variable
def compute():
    temp = 100
    return 5

# 🟠 9. Performance Issue
def build_string():
    s = ""
    for i in range(10000):
        s += str(i)  # Inefficient string building
    return s

# 🟡 10. Deprecated API Usage
import time
def old_function():
    return time.clock()  # Deprecated in Python 3.8+

# 🔵 11. Code Quality – Long Function
def long_function():
    result = 0
    for i in range(200):
        result += i
        # Imagine 150 more lines of code here...
        # This function is intentionally long
        # to test code quality detection
    return result

