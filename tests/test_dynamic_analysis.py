# Dynamic Analysis Test Cases

# 1. Runtime Exception - Division by Zero
def divide_numbers(a, b):
    return a / b  # Will crash if b is 0

# 2. Runtime Exception - Index Out of Range
def get_element(arr, index):
    return arr[index]  # Will crash if index >= len(arr)

# 3. Runtime Exception - Key Error
def get_value(dictionary, key):
    return dictionary[key]  # Will crash if key doesn't exist

# 4. Runtime Exception - Attribute Error
def access_attribute(obj):
    return obj.nonexistent_method()  # Will crash if method doesn't exist

# 5. Runtime Exception - Type Error
def add_values(a, b):
    return a + b  # Will crash if types incompatible

# 6. Infinite Loop Risk
def count_forever():
    i = 0
    while True:  # Infinite loop
        i += 1
        if i > 1000:  # Safety check, but loop continues
            pass
    return i

# 7. Memory Intensive Operation
def create_large_list():
    big_list = []
    for i in range(1000000):  # Large memory allocation
        big_list.append(i * 2)
    return big_list

# 8. Resource Leak - File Not Closed
def read_file_unsafe(path):
    file = open(path, 'r')
    data = file.read()
    # Missing file.close()
    return data

# 9. Performance Issue - Nested Loops
def slow_operation():
    result = 0
    for i in range(1000):
        for j in range(1000):
            for k in range(1000):  # O(n^3) complexity
                result += i * j * k
    return result

# 10. Recursive Function Without Base Case
def recursive_no_base(n):
    return recursive_no_base(n - 1)  # No base case, will stack overflow

# 11. Variable Used Before Assignment
def use_before_assign():
    print(x)  # x not defined yet
    x = 10

# 12. Modifying List While Iterating
def modify_during_iteration():
    items = [1, 2, 3, 4, 5]
    for item in items:
        if item % 2 == 0:
            items.remove(item)  # Dangerous: modifying during iteration
    return items

# 13. Global Variable Mutation
global_var = []

def mutate_global():
    global_var.append(1)  # Modifying global state
    return global_var

# 14. Exception Swallowing
def swallow_exception():
    try:
        result = 1 / 0
    except:
        pass  # Swallowing exception, no logging

# 15. Race Condition Risk
shared_counter = 0

def increment_counter():
    global shared_counter
    shared_counter += 1  # Not thread-safe

# 16. String Concatenation in Loop (Performance)
def build_string_slow():
    result = ""
    for i in range(10000):
        result += str(i)  # Inefficient
    return result

# 17. Unreachable Code
def unreachable():
    return 5
    print("This never executes")  # Unreachable

# 18. Potential None Access
def process_user(user):
    return user.name.upper()  # user might be None

# 19. Circular Reference
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None

def create_circular():
    node1 = Node(1)
    node2 = Node(2)
    node1.next = node2
    node2.next = node1  # Circular reference

# 20. Large String Operations
def concatenate_many_strings():
    result = ""
    for i in range(100000):
        result += "x" * 100  # Very inefficient

