# Sample code file for testing the bug detection framework
# This file contains intentional bugs for demonstration

def process_user_data(user_id, password):
    # Security issue: Hardcoded password
    password = "admin123"
    
    # SQL Injection vulnerability
    query = "SELECT * FROM users WHERE id = " + user_id
    cursor.execute(query)
    
    # Null pointer risk
    user = get_user(user_id)
    email = user.email  # No null check
    
    # Unused variable
    temp_data = "unused"
    
    # Memory leak: File not closed properly
    file = open("data.txt", "r")
    data = file.read()
    # Missing file.close()
    
    return email

def long_function():
    # This function is intentionally long to trigger code quality warning
    x = 1
    y = 2
    z = 3
    a = 4
    b = 5
    c = 6
    d = 7
    e = 8
    f = 9
    g = 10
    h = 11
    i = 12
    j = 13
    k = 14
    l = 15
    m = 16
    n = 17
    o = 18
    p = 19
    q = 20
    r = 21
    s = 22
    t = 23
    u = 24
    v = 25
    w = 26
    x1 = 27
    y1 = 28
    z1 = 29
    a1 = 30
    b1 = 31
    c1 = 32
    d1 = 33
    e1 = 34
    f1 = 35
    g1 = 36
    h1 = 37
    i1 = 38
    j1 = 39
    k1 = 40
    l1 = 41
    m1 = 42
    n1 = 43
    o1 = 44
    p1 = 45
    q1 = 46
    r1 = 47
    s1 = 48
    t1 = 49
    u1 = 50
    return x + y

# Deprecated API usage
result = eval("2 + 2")


