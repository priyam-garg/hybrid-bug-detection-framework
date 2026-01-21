# Dynamic Analysis Test Cases - Actual Runtime Errors

# 1. SyntaxError: Missing colon
def greet()
    print("Hello")

# 2. IndentationError (if syntax error fixed)
def bad_indent():
print("Bad Indent")

# 3. SyntaxError: Unterminated string
msg = "Hello world

# 4. SyntaxError: Invalid function name
def 123abc():
    return 1

# 5. NameError: Undefined variable
def use_undefined():
    print(undefined_var)

# 6. AttributeError: NoneType
def get_domain(user):
    return user.email.split("@")[1]  # user may be None

# 7. TypeError: Type mismatch
def add_wrong_types(price):
    return price + "10"  # int + str

# 8. ZeroDivisionError
def divide(a, b):
    return a / b  # No zero check

# 9. Resource Leak
def read_file_unsafe(path):
    f = open(path, "r")
    data = f.read()
    # Missing f.close()
    return data

# 10. Deprecated API
import time
def old_function():
    return time.clock()  # Deprecated

# 11. IndexError
def get_item(arr, index):
    return arr[index]  # No bounds check

# 12. KeyError
def get_value(d, key):
    return d[key]  # Key may not exist

