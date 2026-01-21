// Sample JavaScript code for testing the bug detection framework
// This file contains intentional bugs for demonstration

function processUserData(userId, password) {
    // Security issue: Hardcoded password
    const password = "admin123";
    
    // SQL Injection vulnerability
    const query = "SELECT * FROM users WHERE id = " + userId;
    db.execute(query);
    
    // Null pointer risk
    const user = getUser(userId);
    const email = user.email; // No null check
    
    // Unused variable
    const tempData = "unused";
    
    // Memory leak: Event listener not removed
    document.addEventListener('click', handleClick);
    // Missing removeEventListener
    
    // Deprecated API
    document.write("Hello");
    
    return email;
}

// Long function
function longFunction() {
    let x = 1, y = 2, z = 3, a = 4, b = 5, c = 6, d = 7, e = 8, f = 9;
    let g = 10, h = 11, i = 12, j = 13, k = 14, l = 15, m = 16, n = 17;
    let o = 18, p = 19, q = 20, r = 21, s = 22, t = 23, u = 24, v = 25;
    let w = 26, x1 = 27, y1 = 28, z1 = 29, a1 = 30, b1 = 31, c1 = 32;
    let d1 = 33, e1 = 34, f1 = 35, g1 = 36, h1 = 37, i1 = 38, j1 = 39;
    let k1 = 40, l1 = 41, m1 = 42, n1 = 43, o1 = 44, p1 = 45, q1 = 46;
    let r1 = 47, s1 = 48, t1 = 49, u1 = 50;
    return x + y;
}

// Direct innerHTML assignment (unsafe)
document.getElementById('content').innerHTML = userInput;


