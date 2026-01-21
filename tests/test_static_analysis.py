# --- MUTABLE DEFAULT ARGUMENT ---

def add_tag(tags=[]):

    tags.append("new")

    return tags





# --- FILE OPENED WITHOUT CONTEXT MANAGER ---

def count_lines(path):

    f = open(path, "r")

    data = f.readlines()

    f.close()

    return len(data)





# --- BARE EXCEPT ---

def read_file(path):

    try:

        return open(path).read()

    except:

        return None





# --- UNUSED VARIABLE ---

def compute():

    temp = 10  # unused variable

    return 5





# --- STRING CONCAT (NOT REAL SQL, GOOD TO TEST FALSE POSITIVE) ---

def fake_query(user):

    query = "SELECT * FROM users WHERE name = '" + user + "'"

    return query





# --- POSSIBLE NONE ERROR (STATIC SHOULD WARN) ---

def get_email(user):

    return user.email.upper()  # user may be None





# --- VERY LONG FUNCTION (CODE QUALITY TEST) ---

def long_function():

    a = 0

    b = 1

    # simulate long function with many lines

    for i in range(150):

        a += b

        b += 1

    return a





# --- DEPRECATED API MOCK ---

def old_api_call():

    import time

    time.clock()  # deprecated in Python 3.8+


