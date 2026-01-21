from flask import Flask, request, jsonify, session
from flask_cors import CORS
import ast
import re
import os
import json
from datetime import datetime
import traceback
from database import db

app = Flask(__name__)
app.secret_key = os.urandom(24)  # For session management
CORS(app, 
     supports_credentials=True,
     origins=['http://localhost:8000', 'http://127.0.0.1:8000'],
     allow_headers=['Content-Type'],
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])  # Enable CORS for frontend with credentials

# Analysis results storage (now using database)
analysis_cache = {}

class StaticAnalyzer:
    """Static code analysis engine"""
    
    def __init__(self):
        self.issues = []
    
    def analyze_code(self, code, filename="unknown"):
        """Analyze code statically"""
        self.issues = []
        self.filename = filename
        
        try:
            # Ensure code is a string
            if not isinstance(code, str):
                code = str(code)
            
            # First, do pattern-based checks that don't require AST
            self._check_sql_injection(code)
            self._check_memory_leaks(code)
            self._check_deprecated_apis(code)
            self._check_security_issues(code)
            self._check_bare_except(code)
            self._check_assignment_in_condition(code)
            self._check_indentation_issues(code)
            self._check_unclosed_strings(code)
            self._check_unclosed_parentheses(code)
            self._check_missing_colons(code)
            self._check_performance_issues(code)
            self._check_invalid_identifiers_pattern(code)  # Pattern-based check
            self._check_type_errors_pattern(code)  # Pattern-based type error detection
            self._check_unused_variables_pattern(code)  # Pattern-based unused variable check
            self._check_mutable_default_args_pattern(code)  # Pattern-based mutable default check
            self._check_null_pointer_pattern(code)  # Pattern-based null pointer check
            
            # Try to parse the code for AST-based checks
            try:
                tree = ast.parse(code)
                
                # Run AST-based analyzers
                self._check_null_pointer(tree)
                self._check_unused_variables(tree)
                self._check_code_quality(tree, code)
                self._check_mutable_default_args(tree)
                self._check_invalid_identifiers(tree)
            except SyntaxError:
                # If parsing fails, we've already caught pattern-based issues
                # The syntax error will be caught below
                pass
            
        except SyntaxError as e:
            # Only add syntax error if we haven't already caught it with pattern matching
            # Check if we already have a similar error
            error_already_reported = False
            error_line = getattr(e, 'lineno', 1)
            for issue in self.issues:
                if issue.get('location', '').startswith(f'{filename}:{error_line}'):
                    error_already_reported = True
                    break
            
            if not error_already_reported:
                error_msg = str(e)
                # Provide more specific error messages
                if 'invalid syntax' in error_msg.lower():
                    if 'expected \':\'' in error_msg:
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Missing Colon',
                            'description': f'Syntax error: Missing colon (:) after function/class definition or control statement. {error_msg}',
                            'location': f'{filename}:{e.lineno}',
                            'severity': 'critical'
                        })
                    elif 'invalid character' in error_msg or 'invalid syntax' in error_msg:
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Invalid Syntax',
                            'description': f'Syntax error: {error_msg}',
                            'location': f'{filename}:{e.lineno}',
                            'severity': 'critical'
                        })
                    else:
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Syntax Error',
                            'description': f'Syntax error: {error_msg}',
                            'location': f'{filename}:{e.lineno}',
                            'severity': 'critical'
                        })
                elif 'EOL' in error_msg or 'unterminated' in error_msg.lower():
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Unclosed String Literal',
                        'description': f'String literal appears to be unclosed. Check for missing closing quote. {error_msg}',
                        'location': f'{filename}:{e.lineno}',
                        'severity': 'critical'
                    })
                elif 'unexpected EOF' in error_msg.lower():
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Unexpected End of File',
                        'description': f'Code appears incomplete. {error_msg}',
                        'location': f'{filename}:{e.lineno}',
                        'severity': 'critical'
                    })
                else:
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Syntax Error',
                        'description': f'Syntax error in code: {error_msg}',
                        'location': f'{filename}:{e.lineno}',
                        'severity': 'critical'
                    })
        except Exception as e:
            self.issues.append({
                'type': 'warning',
                'title': 'Analysis Error',
                'description': f'Error during analysis: {str(e)}',
                'location': filename,
                'severity': 'warning'
            })
        
        return self.issues
    
    def _check_sql_injection(self, code):
        """Check for SQL injection vulnerabilities"""
        # Pattern: direct string concatenation in SQL queries
        sql_patterns = [
            r'execute\s*\(\s*["\'].*%s.*["\']',
            r'query\s*\(\s*["\'].*\+.*["\']',
            r'execute\s*\(\s*f["\'].*\{.*\}.*["\']',
            r'cursor\.execute\s*\(\s*["\'].*\+.*["\']',
        ]
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for SQL query with string concatenation
            if re.search(r'SELECT.*FROM.*WHERE.*\+', line, re.IGNORECASE) or \
               re.search(r'["\'].*SELECT.*FROM.*WHERE.*["\'].*\+', line, re.IGNORECASE):
                self.issues.append({
                    'type': 'critical',
                    'title': 'SQL Injection Vulnerability',
                    'description': 'Direct string concatenation in SQL query detected. Use parameterized queries to prevent SQL injection attacks.',
                    'location': f'{self.filename}:{i}',
                    'severity': 'critical'
                })
            for pattern in sql_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Potential SQL Injection Vulnerability',
                        'description': 'Direct string concatenation in SQL query detected. Use parameterized queries.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
                    break
    
    def _check_null_pointer(self, tree):
        """Check for potential null pointer exceptions"""
        class NullPointerVisitor(ast.NodeVisitor):
            def __init__(self, issues, filename):
                self.issues = issues
                self.filename = filename
                self.function_params = {}  # Track function parameters
            
            def visit_FunctionDef(self, node):
                # Store function parameters
                for arg in node.args.args:
                    self.function_params[arg.arg] = node.lineno
                self.generic_visit(node)
            
            def visit_Attribute(self, node):
                # Check for chained attribute access without null checks
                if isinstance(node.value, ast.Name):
                    var_name = node.value.id
                    # Check if this is a function parameter (likely to be None)
                    if var_name in self.function_params:
                        self.issues.append({
                            'type': 'warning',
                            'title': 'Potential Null Pointer Exception (AttributeError)',
                            'description': f'Accessing attribute "{node.attr}" on parameter "{var_name}" without None check. If {var_name} is None, this will raise AttributeError.',
                            'location': f'{self.filename}:{node.lineno}',
                            'severity': 'warning'
                        })
                    else:
                        # General attribute access warning
                        self.issues.append({
                            'type': 'warning',
                            'title': 'Potential Null Pointer Exception',
                            'description': f'Accessing attribute "{node.attr}" on "{var_name}" without null check. Consider adding None validation.',
                            'location': f'{self.filename}:{node.lineno}',
                            'severity': 'warning'
                        })
                self.generic_visit(node)
        
        visitor = NullPointerVisitor(self.issues, self.filename)
        visitor.visit(tree)
    
    def _check_null_pointer_pattern(self, code):
        """Pattern-based check for null pointer risks (works even with syntax errors)"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments
            if stripped.startswith('#'):
                continue
            # Check for attribute access patterns like: user.email, obj.method, etc.
            # Look for: variable.attribute (with or without return)
            if re.search(r'\b\w+\.\w+', stripped):
                # Extract variable name before the dot
                match = re.search(r'\b(\w+)\.\w+', stripped)
                if match:
                    var_name = match.group(1)
                    # Skip if it's a built-in or common safe patterns
                    if var_name in ['self', 'cls', '__name__', '__file__', 'sqlite3', 'time', 'os', 'sys', 'json', 're']:
                        continue
                    
                    # Skip known safe method calls that never return None
                    # Pattern: conn.cursor(), obj.connect(), etc.
                    # BUT: user.email.split() should still be flagged because user.email is attribute access
                    # Only skip if the method is called directly on the variable (not on an attribute)
                    direct_method_call = re.search(rf'\b{var_name}\.(\w+)\(', stripped)
                    if direct_method_call:
                        method_name = direct_method_call.group(1)
                        # Known safe methods that never return None when called directly on the variable
                        safe_methods = ['cursor', 'connect', 'open', 'read', 'write', 'close']
                        if method_name in safe_methods:
                            # This is a direct method call like conn.cursor(), which is safe
                            continue
                    
                    # Check if there's a None check in previous lines
                    context = '\n'.join(lines[max(0, i-5):i])
                    if not re.search(rf'if\s+{var_name}\s+is\s+not\s+None|if\s+{var_name}\s+!=|if\s+{var_name}|assert\s+{var_name}|{var_name}\s+is\s+None', context, re.IGNORECASE):
                        # Check if it's a function parameter (common case)
                        # Look back up to 30 lines to find function definition
                        func_context = '\n'.join(lines[max(0, i-30):i])
                        
                        # Check if parameter has a default value (especially non-None defaults)
                        # Pattern: def func(param=[]), def func(param={}), def func(param=""), etc.
                        param_with_default = re.search(rf'def\s+\w+\s*\([^)]*\b{var_name}\s*=\s*(\[|\{{|"|\'|\d+)', func_context)
                        if param_with_default:
                            # Parameter has a default value, so it's never None - skip this warning
                            continue
                        
                        # More flexible pattern: def func_name(param1, param2, user, ...) or def func_name(user)
                        if re.search(rf'def\s+\w+\s*\([^)]*\b{var_name}\b', func_context):
                            # Check if it's accessing an attribute (not calling a method directly on the variable)
                            # Pattern: user.email (attribute access) vs conn.cursor() (direct method call)
                            # Match: var.attr where attr is NOT a direct method call
                            attr_match = re.search(rf'\b{var_name}\.(\w+)', stripped)
                            if attr_match:
                                attr_name = attr_match.group(1)
                                # Check if it's a direct method call (var.method()) vs attribute access (var.attr.method())
                                # If the pattern is var.method(, it's a direct method call - skip if it's a safe method
                                direct_call_pattern = rf'\b{var_name}\.{attr_name}\('
                                is_direct_call = re.search(direct_call_pattern, stripped)
                                
                                if is_direct_call:
                                    # This is a direct method call like conn.cursor()
                                    safe_methods = ['cursor', 'connect', 'open', 'read', 'write', 'close']
                                    if attr_name in safe_methods:
                                        continue
                                
                                # Otherwise, it's attribute access (like user.email or user.email.split())
                                # This should be flagged if user could be None
                                # Check if it's in a return statement or used in an expression
                                if 'return' in stripped or re.search(rf'\b{var_name}\.{attr_name}', stripped):
                                    self.issues.append({
                                        'type': 'warning',
                                        'title': 'Potential Null Pointer Exception (AttributeError)',
                                        'description': f'Accessing attribute "{attr_name}" on parameter "{var_name}" without None check. If {var_name} is None, this will raise AttributeError.',
                                        'location': f'{self.filename}:{i}',
                                        'severity': 'warning'
                                    })
    
    def _check_unused_variables(self, tree):
        """Check for unused variables"""
        class UnusedVarVisitor(ast.NodeVisitor):
            def __init__(self, issues, filename):
                self.issues = issues
                self.filename = filename
                self.defined_vars = set()
                self.used_vars = set()
            
            def visit_Assign(self, node):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.defined_vars.add(target.id)
                self.generic_visit(node)
            
            def visit_Name(self, node):
                if isinstance(node.ctx, ast.Load):
                    self.used_vars.add(node.id)
                self.generic_visit(node)
            
            def report(self):
                unused = self.defined_vars - self.used_vars
                for var in unused:
                    if not var.startswith('_'):
                        self.issues.append({
                            'type': 'warning',
                            'title': 'Unused Variable',
                            'description': f'Variable "{var}" is defined but never used.',
                            'location': f'{self.filename}',
                            'severity': 'warning'
                        })
        
        visitor = UnusedVarVisitor(self.issues, self.filename)
        visitor.visit(tree)
        visitor.report()
    
    def _check_memory_leaks(self, code):
        """Check for potential memory leaks"""
        # Check for unclosed file handles
        file_patterns = [
            r'open\s*\([^)]+\)',
        ]
        
        lines = code.split('\n')
        open_count = 0
        close_count = 0
        
        for line in lines:
            if re.search(r'\.open\s*\(|open\s*\(', line):
                open_count += 1
            if re.search(r'\.close\s*\(|with\s+open', line):
                close_count += 1
        
        if open_count > close_count and open_count > 0:
            self.issues.append({
                'type': 'warning',
                'title': 'Potential Memory Leak',
                'description': 'File handles may not be properly closed. Consider using context managers (with statement).',
                'location': f'{self.filename}',
                'severity': 'warning'
            })
        
        # Check for event listeners not removed
        if 'addEventListener' in code and 'removeEventListener' not in code:
            self.issues.append({
                'type': 'warning',
                'title': 'Event Listener Not Removed',
                'description': 'Event listeners added but not removed. May cause memory leaks.',
                'location': f'{self.filename}',
                'severity': 'warning'
            })
    
    def _check_deprecated_apis(self, code):
        """Check for deprecated API usage"""
        deprecated_patterns = {
            r'eval\s*\(': 'Use of eval() is dangerous and deprecated',
            r'document\.write\s*\(': 'document.write() is deprecated',
            r'innerHTML\s*=': 'Direct innerHTML assignment can be unsafe',
            r'time\.clock\s*\(': 'time.clock() is deprecated in Python 3.8+. Use time.perf_counter() instead',
            r'\.clock\s*\(': 'clock() method is deprecated. Use perf_counter() or process_time() instead',
        }
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            for pattern, message in deprecated_patterns.items():
                if re.search(pattern, line):
                    self.issues.append({
                        'type': 'warning',
                        'title': 'Deprecated API Usage',
                        'description': message,
                        'location': f'{self.filename}:{i}',
                        'severity': 'warning'
                    })
    
    def _check_code_quality(self, tree, code):
        """Check code quality issues"""
        class FunctionLengthVisitor(ast.NodeVisitor):
            def __init__(self, issues, filename):
                self.issues = issues
                self.filename = filename
            
            def visit_FunctionDef(self, node):
                # Count lines in function
                func_lines = node.end_lineno - node.lineno if hasattr(node, 'end_lineno') else 0
                if func_lines > 50:
                    severity = 'warning' if func_lines > 100 else 'info'
                    self.issues.append({
                        'type': severity,
                        'title': 'Long Function Detected',
                        'description': f'Function "{node.name}" is {func_lines} lines long. Consider refactoring into smaller functions for better maintainability.',
                        'location': f'{self.filename}:{node.lineno}',
                        'severity': severity
                    })
                self.generic_visit(node)
        
        visitor = FunctionLengthVisitor(self.issues, self.filename)
        visitor.visit(tree)
    
    def _check_security_issues(self, code):
        """Check for security vulnerabilities"""
        # Check for hardcoded passwords/secrets
        secret_patterns = [
            r'password\s*=\s*["\'][^"\']+["\']',
            r'api_key\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']',
        ]
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            for pattern in secret_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Hardcoded Secret Detected',
                        'description': 'Potential hardcoded password, API key, or secret found. Use environment variables instead.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
                    break
    
    def _check_mutable_default_args(self, tree):
        """Check for mutable default arguments"""
        class MutableDefaultVisitor(ast.NodeVisitor):
            def __init__(self, issues, filename):
                self.issues = issues
                self.filename = filename
            
            def visit_FunctionDef(self, node):
                for default in node.args.defaults:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        self.issues.append({
                            'type': 'warning',
                            'title': 'Mutable Default Argument',
                            'description': f'Function "{node.name}" has a mutable default argument. This can lead to unexpected behavior. Use None as default instead.',
                            'location': f'{self.filename}:{node.lineno}',
                            'severity': 'warning'
                        })
                self.generic_visit(node)
        
        visitor = MutableDefaultVisitor(self.issues, self.filename)
        visitor.visit(tree)
    
    def _check_mutable_default_args_pattern(self, code):
        """Pattern-based check for mutable default arguments (works even with syntax errors)"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Check for function definitions with mutable defaults: def func(arg=[])
            # Pattern: def name(... arg=[ or arg={ or arg={
            if re.search(r'def\s+\w+\s*\([^)]*=\s*\[', stripped):
                match = re.search(r'def\s+(\w+)\s*\([^)]*(\w+)\s*=\s*\[', stripped)
                if match:
                    func_name = match.group(1)
                    arg_name = match.group(2) if len(match.groups()) > 1 else 'argument'
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Mutable Default Argument',
                        'description': f'Function "{func_name}" has a mutable default argument (list). This is a classic Python bug that causes unexpected shared state between function calls. Use None as default instead: def {func_name}({arg_name}=None):',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
            elif re.search(r'def\s+\w+\s*\([^)]*=\s*\{', stripped):
                match = re.search(r'def\s+(\w+)\s*\([^)]*(\w+)\s*=\s*\{', stripped)
                if match:
                    func_name = match.group(1)
                    arg_name = match.group(2) if len(match.groups()) > 1 else 'argument'
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Mutable Default Argument',
                        'description': f'Function "{func_name}" has a mutable default argument (dict). This causes unexpected shared state. Use None as default instead.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
    
    def _check_bare_except(self, code):
        """Check for bare except clauses"""
        lines = code.split('\n')
        in_try = False
        try_line = 0
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('try:'):
                in_try = True
                try_line = i
            elif in_try and stripped.startswith('except:'):
                # Check if it's a bare except (no exception type)
                if re.match(r'^\s*except\s*:', stripped):
                    self.issues.append({
                        'type': 'warning',
                        'title': 'Bare Except Clause',
                        'description': 'Bare except clause catches all exceptions, including system exits. Specify exception types explicitly.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'warning'
                    })
                in_try = False
            elif in_try and (stripped.startswith('except ') or stripped.startswith('except\t')):
                in_try = False
    
    def _check_assignment_in_condition(self, code):
        """Check for assignment operator (=) used in condition instead of comparison (==)"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for if/while with = instead of ==
            if re.search(r'\b(if|while)\s+[^=]+=\s+[^=]', line) and '==' not in line:
                # Make sure it's not == or != or <= or >=
                if not re.search(r'[=!<>]=', line):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Assignment in Condition',
                        'description': 'Using assignment operator (=) in condition instead of comparison (==). This will always assign and may cause unexpected behavior.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
    
    def _check_invalid_identifiers(self, tree):
        """Check for invalid function/variable names"""
        class InvalidIdentifierVisitor(ast.NodeVisitor):
            def __init__(self, issues, filename):
                self.issues = issues
                self.filename = filename
            
            def visit_FunctionDef(self, node):
                # Check if function name starts with a number
                if node.name and node.name[0].isdigit():
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Invalid Function Name',
                        'description': f'Function name "{node.name}" is invalid. Identifiers cannot start with a number.',
                        'location': f'{self.filename}:{node.lineno}',
                        'severity': 'critical'
                    })
                self.generic_visit(node)
            
            def visit_Name(self, node):
                # Check if variable name starts with a number
                if node.id and len(node.id) > 0 and node.id[0].isdigit():
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Invalid Variable Name',
                        'description': f'Variable name "{node.id}" is invalid. Identifiers cannot start with a number.',
                        'location': f'{self.filename}:{node.lineno}',
                        'severity': 'critical'
                    })
                self.generic_visit(node)
        
        visitor = InvalidIdentifierVisitor(self.issues, self.filename)
        visitor.visit(tree)
    
    def _check_indentation_issues(self, code):
        """Check for potential indentation issues"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip empty lines and comments
            if not stripped or stripped.startswith('#'):
                continue
            
            # Check for function definition followed by unindented code
            if i > 1:
                prev_line = lines[i-2] if i > 1 else ''
                prev_stripped = prev_line.strip() if prev_line else ''
                
                # If previous line is a function/class definition with colon
                if prev_stripped and (prev_stripped.endswith(':') or re.match(r'^\s*(def|class|if|elif|else|for|while|try|except|finally|with)\s+', prev_stripped)):
                    # Current line should be indented if it's not empty, not a comment, and not another def/class
                    if stripped and not stripped.startswith('def ') and not stripped.startswith('class ') and not stripped.startswith('#'):
                        # Check if line starts at column 0 (no indentation) or has very little indentation
                        if line and (not line[0].isspace() or (line[0] == ' ' and len(line) - len(line.lstrip()) < 4 and not re.match(r'^\s{1,3}(def|class|#)', line))):
                            # Make sure it's not a decorator or import
                            if not stripped.startswith('@') and not stripped.startswith('import ') and not stripped.startswith('from '):
                                self.issues.append({
                                    'type': 'critical',
                                    'title': 'Indentation Error',
                                    'description': f'Code after function/class definition or control statement should be indented. Line "{stripped[:50]}" appears to have incorrect indentation.',
                                    'location': f'{self.filename}:{i}',
                                    'severity': 'critical'
                                })
    
    def _check_performance_issues(self, code):
        """Check for performance anti-patterns"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for string concatenation in loops (inefficient)
            if re.search(r's\s*\+=\s*str\(', line) or re.search(r's\s*\+=\s*["\']', line):
                # Check if it's inside a loop (previous lines)
                context = '\n'.join(lines[max(0, i-5):i])
                if re.search(r'\bfor\s+.*\bin\s+', context) or re.search(r'\bwhile\s+', context):
                    self.issues.append({
                        'type': 'warning',
                        'title': 'Performance Anti-pattern: String Concatenation in Loop',
                        'description': 'String concatenation in a loop is inefficient. Consider using ''.join() or list comprehension for better performance.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'warning'
                    })
    
    def _check_unclosed_strings(self, code):
        """Check for unclosed string literals"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comments
            if stripped.startswith('#'):
                continue
            
            # Check for assignment with string literal
            if re.search(r'=\s*["\']', line):
                # Check if line has opening quote but no closing quote
                # Pattern: variable = "text (without closing quote)
                # Or: variable = 'text (without closing quote)
                
                # Check for double quotes
                if re.search(r'=\s*"[^"]*$', line) and not line.rstrip().endswith('"'):
                    # Count unescaped quotes
                    quote_count = 0
                    escape_next = False
                    for char in line:
                        if escape_next:
                            escape_next = False
                            continue
                        if char == '\\':
                            escape_next = True
                            continue
                        if char == '"':
                            quote_count += 1
                    
                    # If odd number of quotes, string is unclosed
                    if quote_count % 2 != 0:
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Unclosed String Literal',
                            'description': 'String literal is unclosed. Missing closing double quote ("). This will cause SyntaxError: EOL while scanning string literal.',
                            'location': f'{self.filename}:{i}',
                            'severity': 'critical'
                        })
                        continue
                
                # Check for single quotes
                if re.search(r"=\s*'[^']*$", line) and not line.rstrip().endswith("'"):
                    # Count unescaped quotes
                    quote_count = 0
                    escape_next = False
                    for char in line:
                        if escape_next:
                            escape_next = False
                            continue
                        if char == '\\':
                            escape_next = True
                            continue
                        if char == "'":
                            quote_count += 1
                    
                    # If odd number of quotes, string is unclosed
                    if quote_count % 2 != 0:
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Unclosed String Literal',
                            'description': "String literal is unclosed. Missing closing single quote ('). This will cause SyntaxError: EOL while scanning string literal.",
                            'location': f'{self.filename}:{i}',
                            'severity': 'critical'
                        })
                        continue
                
                # Also check for pattern: variable = "text (ends with quote but no closing quote before newline)
                # This catches cases like: msg = "Hello world (missing closing quote)
                if re.search(r'=\s*["\'][^"\']*$', line):
                    # If line ends without a closing quote after the opening quote
                    match = re.search(r'=\s*(["\'])([^"\']*)$', line)
                    if match:
                        quote_char = match.group(1)
                        content = match.group(2)
                        # If there's content but no closing quote, it's unclosed
                        if content and not line.rstrip().endswith(quote_char):
                            self.issues.append({
                                'type': 'critical',
                                'title': 'Unclosed String Literal',
                                'description': f'String literal is unclosed. Missing closing {quote_char} quote. This will cause SyntaxError: EOL while scanning string literal.',
                                'location': f'{self.filename}:{i}',
                                'severity': 'critical'
                            })
    
    def _check_unclosed_parentheses(self, code):
        """Check for unclosed parentheses"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            open_parens = line.count('(')
            close_parens = line.count(')')
            if open_parens > close_parens:
                # Check if line ends with opening paren (likely unclosed)
                stripped = line.strip()
                if stripped.endswith('(') or (open_parens - close_parens) > 0:
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Unclosed Parentheses',
                        'description': f'Missing closing parenthesis. Found {open_parens} opening but {close_parens} closing.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
    
    def _check_missing_colons(self, code):
        """Check for missing colons after function/class definitions"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Check for function definition without colon
            if re.match(r'^\s*def\s+\w+\s*\([^)]*\)\s*$', stripped):
                self.issues.append({
                    'type': 'critical',
                    'title': 'Missing Colon After Function Definition',
                    'description': 'Function definition is missing a colon at the end. Expected: def function():',
                    'location': f'{self.filename}:{i}',
                    'severity': 'critical'
                })
    
    def _check_invalid_identifiers_pattern(self, code):
        """Pattern-based check for invalid identifiers (works even with syntax errors)"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Check for function definition with invalid name (starts with number)
            if re.search(r'def\s+\d', stripped):
                match = re.search(r'def\s+(\d\w*)', stripped)
                if match:
                    func_name = match.group(1)
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Invalid Function Name',
                        'description': f'Function name "{func_name}" is invalid. Identifiers cannot start with a number. Function names must start with a letter or underscore.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
    
    def _check_type_errors_pattern(self, code):
        """Pattern-based check for obvious type errors"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Check for int + str pattern (common type error)
            # Look for patterns like: return price + "10" or result = num + "text"
            if re.search(r'\+\s*["\']', stripped) or re.search(r'["\']\s*\+', stripped):
                # Check if there's a type hint or numeric variable nearby
                context = '\n'.join(lines[max(0, i-3):i+1])
                if re.search(r':\s*int|price|num|count|total|amount', context, re.IGNORECASE):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Potential Type Error',
                        'description': 'Mixing integer and string types detected. This will cause TypeError at runtime. Check: int + str operations.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
    
    def _check_unused_variables_pattern(self, code):
        """Pattern-based check for potentially unused variables"""
        lines = code.split('\n')
        # Simple heuristic: variables assigned but only used in comments
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            # Check for simple assignments like "temp = value" or "var = 100"
            # Match: variable = number (with optional spaces)
            if re.match(r'^\s*\w+\s*=\s*\d+\s*(#.*)?$', stripped) and not stripped.startswith('#'):
                var_match = re.match(r'^\s*(\w+)\s*=', stripped)
                if var_match:
                    var_name = var_match.group(1)
                    # Skip common variable names that might be used later
                    if var_name.lower() in ['i', 'j', 'k', 'x', 'y', 'z', 'n', 'count', 'index', 'result', 'data']:
                        continue
                    
                    # Check if variable is used in next few lines (within function scope)
                    # Look ahead up to 20 lines or until next function definition
                    lookahead_end = min(len(lines), i + 20)
                    for j in range(i, lookahead_end):
                        if j < len(lines) and re.match(r'^\s*def\s+', lines[j]):
                            lookahead_end = j
                            break
                    
                    next_lines = '\n'.join(lines[i:lookahead_end])
                    # Remove comments to check actual usage
                    next_lines_clean = re.sub(r'#.*', '', next_lines)
                    
                    # Exclude the assignment line itself from the check
                    if '\n' in next_lines_clean:
                        next_lines_clean = next_lines_clean.split('\n', 1)[1]
                    
                    # Check if variable appears in the cleaned code (not just in comments)
                    # Use word boundary to avoid partial matches
                    var_usage_pattern = r'\b' + re.escape(var_name) + r'\b'
                    if not re.search(var_usage_pattern, next_lines_clean):
                        # Check if there's a return statement soon after (indicates end of function logic)
                        if 'return' in next_lines[:400]:
                            self.issues.append({
                                'type': 'warning',
                                'title': 'Potentially Unused Variable',
                                'description': f'Variable "{var_name}" is assigned but appears unused in the function. Consider removing if not needed.',
                                'location': f'{self.filename}:{i}',
                                'severity': 'warning'
                            })
    
    def _check_syntax_errors(self, code):
        """Check for common syntax errors using pattern matching"""
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Check for missing colon after function/class/if/for/while definitions
            if re.match(r'^\s*def\s+\w+\s*\([^)]*\)\s*$', stripped):
                # Function definition without colon
                self.issues.append({
                    'type': 'critical',
                    'title': 'Missing Colon After Function Definition',
                    'description': 'Function definition is missing a colon at the end. Expected: def function():',
                    'location': f'{self.filename}:{i}',
                    'severity': 'critical'
                })
            
            # Check for assignment in if statement (should be ==)
            if re.search(r'\bif\s+.*=\s+[^=]', stripped) and '==' not in stripped:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Assignment in If Statement',
                    'description': 'Using = instead of == in if statement. This assigns instead of comparing. Use == for comparison.',
                    'location': f'{self.filename}:{i}',
                    'severity': 'critical'
                })
            
            # Check for unclosed string (odd number of quotes)
            single_quotes = stripped.count("'") - stripped.count("\\'")
            double_quotes = stripped.count('"') - stripped.count('\\"')
            if (single_quotes % 2 != 0 and "'" in stripped) or (double_quotes % 2 != 0 and '"' in stripped):
                # Check if it's a string assignment
                if '=' in stripped and ('"' in stripped or "'" in stripped):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Unclosed String Literal',
                        'description': 'String literal appears to be unclosed. Check for missing closing quote.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
            
            # Check for invalid function name (starts with number)
            if re.match(r'^\s*def\s+\d', stripped):
                self.issues.append({
                    'type': 'critical',
                    'title': 'Invalid Function Name',
                    'description': 'Function name cannot start with a number. Function names must start with a letter or underscore.',
                    'location': f'{self.filename}:{i}',
                    'severity': 'critical'
                })
            
            # Check for unclosed parentheses
            open_parens = stripped.count('(')
            close_parens = stripped.count(')')
            if open_parens > close_parens and '(' in stripped:
                # Check if it's an assignment or function call
                if '=' in stripped or re.search(r'\w\s*\(', stripped):
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Unclosed Parentheses',
                        'description': f'Missing closing parenthesis. Found {open_parens} opening but {close_parens} closing.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical'
                    })
            
            # Check for indentation issues (code after function def without proper indentation)
            if i > 0 and i < len(lines):
                prev_line = lines[i-1].strip() if i > 1 else ""
                if prev_line and re.match(r'^\s*def\s+', prev_line) and stripped and not stripped.startswith('#') and not stripped.startswith('def') and not stripped.startswith('class'):
                    # Check if current line has no indentation but should have
                    if not line.startswith(' ') and not line.startswith('\t') and line.strip():
                        self.issues.append({
                            'type': 'critical',
                            'title': 'Indentation Error',
                            'description': 'Code after function definition should be indented. Expected indented block.',
                            'location': f'{self.filename}:{i}',
                            'severity': 'critical'
                        })


class DynamicAnalyzer:
    """Dynamic runtime analysis engine"""
    
    def __init__(self):
        self.issues = []
    
    def analyze_code(self, code, filename="unknown"):
        """Analyze code dynamically by attempting safe execution"""
        self.issues = []
        self.filename = filename
        
        try:
            # Ensure code is a string
            if not isinstance(code, str):
                code = str(code)
            
            # FIRST: Check for syntax errors (they prevent execution)
            syntax_error = None
            try:
                compile(code, filename, 'exec')
            except SyntaxError as e:
                syntax_error = e
                self.issues.append({
                    'type': 'critical',
                    'title': 'Syntax Error (Prevents Execution)',
                    'description': f'Syntax error detected: {str(e)}. Code cannot execute due to syntax error at line {getattr(e, "lineno", "unknown")}. Fix syntax errors before runtime analysis can proceed.',
                    'location': f'{filename}:{getattr(e, "lineno", "unknown")}',
                    'severity': 'critical',
                    'executionTime': 'N/A - Code cannot execute',
                    'errorType': 'SyntaxError'
                })
                # Still do pattern-based checks even with syntax errors
            except IndentationError as e:
                syntax_error = e
                self.issues.append({
                    'type': 'critical',
                    'title': 'Indentation Error (Prevents Execution)',
                    'description': f'Indentation error: {str(e)}. Code block not properly indented at line {getattr(e, "lineno", "unknown")}. Python requires consistent indentation.',
                    'location': f'{filename}:{getattr(e, "lineno", "unknown")}',
                    'severity': 'critical',
                    'executionTime': 'N/A - Code cannot execute',
                    'errorType': 'IndentationError'
                })
            except Exception as e:
                # Other compilation errors
                self.issues.append({
                    'type': 'critical',
                    'title': 'Code Compilation Error',
                    'description': f'Code cannot be compiled: {type(e).__name__}: {str(e)}',
                    'location': f'{filename}',
                    'severity': 'critical',
                    'executionTime': 'N/A',
                    'errorType': type(e).__name__
                })
                syntax_error = e
            
            # Pattern-based analysis (works even with syntax errors)
            self._check_runtime_risks(code)
            self._check_performance_issues(code)
            self._check_resource_usage(code)
            self._check_infinite_loops(code)
            self._check_recursion_risks(code)
            self._check_exception_handling(code)
            self._check_thread_safety(code)
            self._check_memory_patterns(code)
            
            # If syntax error exists, return early (can't execute)
            if syntax_error:
                return self.issues
            
            # Safe execution environment
            safe_globals = {
                '__builtins__': {
                    'len': len,
                    'str': str,
                    'int': int,
                    'float': float,
                    'list': list,
                    'dict': dict,
                    'print': print,
                    'range': range,
                }
            }
            
            # Try to execute and catch runtime errors
            try:
                exec(code, safe_globals)
            except ZeroDivisionError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Syntax Error (Prevents Execution)',
                    'description': f'Syntax error detected: {str(e)}. Code cannot execute due to syntax error at line {getattr(e, "lineno", "unknown")}. Fix syntax errors before runtime analysis.',
                    'location': f'{filename}:{getattr(e, "lineno", "unknown")}',
                    'severity': 'critical',
                    'executionTime': 'N/A - Code cannot execute'
                })
                # Return early since code can't execute
                return self.issues
            except Exception as e:
                # Other compilation errors
                self.issues.append({
                    'type': 'critical',
                    'title': 'Code Compilation Error',
                    'description': f'Code cannot be compiled: {type(e).__name__}: {str(e)}',
                    'location': f'{filename}',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
                return self.issues
            
            # Try to execute and catch runtime errors
            try:
                exec(code, safe_globals)
            except ZeroDivisionError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime ZeroDivisionError',
                    'description': f'Division by zero detected: {str(e)}. Add validation to prevent division by zero.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except IndexError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime IndexError',
                    'description': f'Index out of range: {str(e)}. Add bounds checking before accessing list/array elements.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except KeyError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime KeyError',
                    'description': f'Dictionary key not found: {str(e)}. Use .get() method or check key existence.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except TypeError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime TypeError Detected',
                    'description': f'TypeError during execution: {str(e)}. Check type compatibility.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except AttributeError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime AttributeError',
                    'description': f'AttributeError: {str(e)}. Object may not have this attribute. Add None checks.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except NameError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime NameError',
                    'description': f'Variable or name not defined: {str(e)}. Variable used before assignment or not defined. Ensure variable is defined before use.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except RecursionError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime RecursionError',
                    'description': f'Maximum recursion depth exceeded: {str(e)}. Check for missing base case or infinite recursion.',
                    'location': f'{filename}:Runtime',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except IndentationError as e:
                self.issues.append({
                    'type': 'critical',
                    'title': 'Runtime IndentationError',
                    'description': f'Indentation error: {str(e)}. Code block not properly indented. Python requires consistent indentation.',
                    'location': f'{filename}:{getattr(e, "lineno", "Runtime")}',
                    'severity': 'critical',
                    'executionTime': 'N/A'
                })
            except ValueError as e:
                self.issues.append({
                    'type': 'warning',
                    'title': 'Runtime ValueError',
                    'description': f'Value error: {str(e)}. Invalid value passed to function or operation.',
                    'location': f'{filename}:Runtime',
                    'severity': 'warning',
                    'executionTime': 'N/A'
                })
            except Exception as e:
                self.issues.append({
                    'type': 'warning',
                    'title': 'Runtime Exception',
                    'description': f'Exception during execution: {type(e).__name__}: {str(e)}',
                    'location': f'{filename}:Runtime',
                    'severity': 'warning',
                    'executionTime': 'N/A'
                })
            
            # Check for deprecation warnings
            import warnings
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                try:
                    exec(code, safe_globals)
                    for warning in w:
                        if issubclass(warning.category, DeprecationWarning):
                            self.issues.append({
                                'type': 'warning',
                                'title': 'Deprecation Warning',
                                'description': f'Deprecated API usage detected: {str(warning.message)}. This may stop working in future Python versions.',
                                'location': f'{filename}:Runtime',
                                'severity': 'warning',
                                'executionTime': 'N/A'
                            })
                except:
                    pass  # Already caught above
            
        except Exception as e:
            self.issues.append({
                'type': 'warning',
                'title': 'Dynamic Analysis Error',
                'description': f'Error during dynamic analysis: {str(e)}',
                'location': filename,
                'severity': 'warning'
            })
        
        return self.issues
    
    def _check_runtime_risks(self, code):
        """Check for common runtime risk patterns"""
        if not isinstance(code, str):
            code = str(code)
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Division by zero risk
            if re.search(r'/\s*\w+', line) and '/' in line:
                context_lines = lines[max(0, i-3):i]
                context = '\n'.join(context_lines) if isinstance(context_lines, list) else str(context_lines)
                if not re.search(r'if.*!=.*0|if.*>.*0|if.*<.*0', context):
                    self.issues.append({
                        'type': 'warning',
                        'title': 'Potential Division by Zero',
                        'description': 'Division operation detected without explicit zero check. May cause ZeroDivisionError at runtime.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'warning',
                        'executionTime': 'N/A'
                    })
            
            # Index access without bounds check
            if re.search(r'\[\s*\w+\s*\]', line) and not re.search(r'len\(|range\(|if.*len|if.*<', line):
                self.issues.append({
                    'type': 'warning',
                    'title': 'Potential IndexError',
                    'description': 'Array/list access without bounds checking. May cause IndexError if index is out of range.',
                    'location': f'{self.filename}:{i}',
                    'severity': 'warning',
                    'executionTime': 'N/A'
                })
            
            # Dictionary access without key check
            if re.search(r'\[\s*["\']?\w+["\']?\s*\]', line) and 'dict' in line.lower():
                if not re.search(r'\.get\(|if.*in|if.*has_key', line):
                    self.issues.append({
                        'type': 'warning',
                        'title': 'Potential KeyError',
                        'description': 'Dictionary access without key existence check. Use .get() method or check key first.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'warning',
                        'executionTime': 'N/A'
                    })
    
    def _check_performance_issues(self, code):
        """Check for performance issues"""
        # Check for nested loops
        lines = code.split('\n')
        loop_depth = 0
        max_depth = 0
        
        for i, line in enumerate(lines, 1):
            if re.search(r'\b(for|while)\s+', line):
                loop_depth += 1
                max_depth = max(max_depth, loop_depth)
            if re.search(r'\}', line) or re.search(r'\bpass\b', line):
                if loop_depth > 0:
                    loop_depth -= 1
        
        if max_depth > 2:
            self.issues.append({
                'type': 'warning',
                'title': 'Performance Issue: Deeply Nested Loops',
                'description': f'Deeply nested loops detected (depth: {max_depth}). This creates O(n^{max_depth}) complexity. Consider optimizing algorithm.',
                'location': f'{self.filename}',
                'severity': 'warning',
                'executionTime': 'May be very slow'
            })
        
        # Check for large range operations
        if re.search(r'range\s*\(\s*\d{4,}', code):
            self.issues.append({
                'type': 'info',
                'title': 'Large Range Operation',
                'description': 'Large range() operation detected. May consume significant memory and time.',
                'location': f'{self.filename}',
                'severity': 'info',
                'executionTime': 'Potentially slow'
            })
    
    def _check_resource_usage(self, code):
        """Check for resource usage issues"""
        # Check for file operations
        if re.search(r'open\s*\(', code) and not re.search(r'with\s+open', code):
            self.issues.append({
                'type': 'warning',
                'title': 'Resource Leak Risk',
                'description': 'File opened without context manager. May not be properly closed, causing resource leak.',
                'location': f'{self.filename}',
                'severity': 'warning',
                'memoryUsage': 'File handle may leak'
            })
        
        # Check for large data structures
        if re.search(r'range\s*\(\s*\d{5,}', code) or re.search(r'\[\s*\]\s*\*\s*\d{4,}', code):
            self.issues.append({
                'type': 'info',
                'title': 'High Memory Usage',
                'description': 'Large data structure creation detected. Monitor memory usage during execution.',
                'location': f'{self.filename}',
                'severity': 'info',
                'memoryUsage': 'High'
            })
    
    def _check_infinite_loops(self, code):
        """Check for potential infinite loops"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for while True without break
            if re.search(r'while\s+True\s*:', line):
                # Check if there's a break in the following lines
                context = '\n'.join(lines[i:min(len(lines), i+20)])
                if 'break' not in context and 'return' not in context:
                    self.issues.append({
                        'type': 'critical',
                        'title': 'Potential Infinite Loop',
                        'description': 'while True loop detected without break or return. May cause infinite execution.',
                        'location': f'{self.filename}:{i}',
                        'severity': 'critical',
                        'executionTime': 'Infinite'
                    })
    
    def _check_recursion_risks(self, code):
        """Check for recursion issues"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for recursive calls
            func_name = None
            if re.search(r'def\s+(\w+)', line):
                func_name = re.search(r'def\s+(\w+)', line).group(1)
            
            if func_name:
                # Check if function calls itself
                context = '\n'.join(lines[i:])
                if re.search(rf'\b{func_name}\s*\(', context):
                    # Check for base case
                    if not re.search(r'if.*return|if.*==|if.*<=|if.*>=', context[:500]):
                        self.issues.append({
                            'type': 'warning',
                            'title': 'Recursion Without Base Case',
                            'description': f'Recursive function "{func_name}" may lack base case, risking stack overflow.',
                            'location': f'{self.filename}:{i}',
                            'severity': 'warning',
                            'executionTime': 'May cause RecursionError'
                        })
    
    def _check_exception_handling(self, code):
        """Check for exception handling issues"""
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for bare except
            if re.search(r'except\s*:\s*$', line) or re.search(r'except\s*:\s*pass', line):
                self.issues.append({
                    'type': 'warning',
                    'title': 'Exception Swallowing',
                    'description': 'Bare except clause catches all exceptions without handling. May hide important errors.',
                    'location': f'{self.filename}:{i}',
                    'severity': 'warning',
                    'executionTime': 'N/A'
                })
    
    def _check_thread_safety(self, code):
        """Check for thread safety issues"""
        if re.search(r'global\s+\w+', code) and re.search(r'\+\+|--|\+=\s*\d', code):
            self.issues.append({
                'type': 'warning',
                'title': 'Potential Race Condition',
                'description': 'Global variable mutation detected. May cause race conditions in multi-threaded environments.',
                'location': f'{self.filename}',
                'severity': 'warning',
                'executionTime': 'N/A'
            })
    
    def _check_memory_patterns(self, code):
        """Check for memory-related patterns"""
        # Check for list modification during iteration
        if re.search(r'for\s+.*\s+in\s+\w+:', code) and re.search(r'\.remove\(|\.append\(|\.insert\(', code):
            self.issues.append({
                'type': 'warning',
                'title': 'Modifying List During Iteration',
                'description': 'List modification during iteration detected. May cause unexpected behavior or errors.',
                'location': f'{self.filename}',
                'severity': 'warning',
                'executionTime': 'N/A'
            })


class HybridAnalyzer:
    """Hybrid analysis combining static and dynamic results"""
    
    @staticmethod
    def correlate_results(static_results, dynamic_results):
        """Correlate static and dynamic analysis results"""
        correlated = []
        verified_issues = set()
        processed_static = set()
        processed_dynamic = set()
        
        # Create keyword mappings for better correlation
        keyword_map = {
            'sql': ['sql', 'injection', 'query', 'execute'],
            'null': ['null', 'none', 'pointer', 'nonetype', 'attribute'],
            'memory': ['memory', 'leak', 'resource', 'file', 'handle', 'close'],
            'performance': ['performance', 'slow', 'inefficient', 'loop', 'nested', 'range'],
            'exception': ['exception', 'error', 'crash', 'runtime', 'zero', 'index', 'key'],
            'security': ['security', 'vulnerability', 'injection', 'hardcoded'],
            'deprecated': ['deprecated', 'clock', 'old', 'perf_counter'],
            'type': ['type', 'typeerror', 'mismatch', 'int', 'str'],
        }
        
        # Step 1: Find verified issues (found in both analyses)
        for static_result in static_results:
            static_title = static_result.get('title', '').lower()
            static_desc = static_result.get('description', '').lower()
            static_idx = static_results.index(static_result)
            
            best_match = None
            best_score = 0
            
            for dynamic_result in dynamic_results:
                dynamic_title = dynamic_result.get('title', '').lower()
                dynamic_desc = dynamic_result.get('description', '').lower()
                dynamic_idx = dynamic_results.index(dynamic_result)
                
                # Calculate match score
                score = 0
                match_key = None
                
                # Check keyword matches
                for key, keywords in keyword_map.items():
                    static_match = any(kw in static_title or kw in static_desc for kw in keywords)
                    dynamic_match = any(kw in dynamic_title or kw in dynamic_desc for kw in keywords)
                    
                    if static_match and dynamic_match:
                        score += 10
                        match_key = key
                
                # Check direct title/description matches
                if static_title in dynamic_title or dynamic_title in static_title:
                    score += 5
                if any(word in dynamic_title for word in static_title.split() if len(word) > 4):
                    score += 3
                if any(word in dynamic_desc for word in static_desc.split() if len(word) > 5):
                    score += 2
                
                # Check for similar error types
                if 'sql' in static_title and 'sql' in dynamic_title:
                    score += 8
                if 'memory' in static_title and 'memory' in dynamic_title:
                    score += 8
                if 'leak' in static_title and 'leak' in dynamic_title:
                    score += 8
                if 'deprecated' in static_title and 'deprecated' in dynamic_title:
                    score += 8
                if 'performance' in static_title and 'performance' in dynamic_title:
                    score += 8
                
                if score > best_score:
                    best_score = score
                    best_match = (dynamic_result, dynamic_idx, match_key)
            
            # If good match found, create verified issue
            if best_match and best_score >= 5:
                dynamic_result, dynamic_idx, match_key = best_match
                issue_id = f"verified_{static_idx}_{dynamic_idx}"
                
                if issue_id not in verified_issues:
                    verified_issues.add(issue_id)
                    processed_static.add(static_idx)
                    processed_dynamic.add(dynamic_idx)
                    
                    # Combine descriptions
                    combined_desc = f"🔍 VERIFIED by both analyses (confidence: {'High' if best_score >= 10 else 'Medium'}). "
                    combined_desc += f"Static: {static_result.get('description', '')} "
                    combined_desc += f"Dynamic: {dynamic_result.get('description', '')}"
                    
                    correlated.append({
                        **static_result,
                        'title': f'✅ Verified: {static_result.get("title", "")}',
                        'description': combined_desc,
                        'verified': True,
                        'staticFound': True,
                        'dynamicFound': True,
                        'confidence': 'High' if best_score >= 10 else 'Medium',
                        'matchScore': best_score,
                        'severity': 'critical' if static_result.get('severity') == 'critical' or dynamic_result.get('severity') == 'critical' else static_result.get('severity', 'warning')
                    })
        
        # Step 2: Add important static-only findings
        for idx, result in enumerate(static_results):
            if idx not in processed_static:
                severity = result.get('severity', 'warning')
                if severity in ['critical', 'warning'] or 'SQL' in result.get('title', '') or 'Security' in result.get('title', ''):
                    correlated.append({
                        **result,
                        'verified': False,
                        'staticFound': True,
                        'dynamicFound': False,
                        'confidence': 'Medium',
                        'note': 'Detected by static analysis only'
                    })
        
        # Step 3: Add important dynamic-only findings
        for idx, result in enumerate(dynamic_results):
            if idx not in processed_dynamic:
                severity = result.get('severity', 'warning')
                title = result.get('title', '')
                if severity == 'critical' or 'Runtime' in title or 'Error' in title:
                    correlated.append({
                        **result,
                        'verified': False,
                        'staticFound': False,
                        'dynamicFound': True,
                        'confidence': 'Medium',
                        'note': 'Detected by dynamic analysis only - runtime issue'
                    })
        
        # Sort by severity and verification status
        severity_order = {'critical': 0, 'warning': 1, 'info': 2}
        correlated.sort(key=lambda x: (
            not x.get('verified', False),  # Verified first
            severity_order.get(x.get('severity', 'warning'), 3)
        ))
        
        return correlated


# API Routes

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Bug Detection Framework API is running'})

# Authentication endpoints
@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password required'}), 400
        
        user = db.authenticate_user(username, password)
        if user:
            # Create session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            return jsonify({
                'success': True,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role'],
                    'email': user.get('email')
                }
            })
        else:
            return jsonify({'success': False, 'error': 'Invalid username or password'}), 401
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out successfully'})

@app.route('/api/auth/check', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        user = db.get_user_by_id(session['user_id'])
        if user:
            return jsonify({
                'success': True,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role']
                }
            })
    return jsonify({'success': False, 'authenticated': False}), 401

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        password = data.get('password', '')
        email = data.get('email', '').strip() or None
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password are required'}), 400
        
        if len(username) < 3:
            return jsonify({'success': False, 'error': 'Username must be at least 3 characters long'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters long'}), 400
        
        # Check if username already exists
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'error': 'Username already exists'}), 400
        conn.close()
        
        # Create user
        user_id = db.create_user(username, password, email, role='user')
        
        if user_id:
            # Auto-login after registration
            user = db.authenticate_user(username, password)
            if user:
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                
                return jsonify({
                    'success': True,
                    'message': 'Account created successfully',
                    'user': {
                        'id': user['id'],
                        'username': user['username'],
                        'role': user['role'],
                        'email': user.get('email')
                    }
                })
        
        return jsonify({'success': False, 'error': 'Failed to create account. Please try again.'}), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/analyze/static', methods=['POST'])
def analyze_static():
    """Static analysis endpoint"""
    try:
        data = request.json
        code = data.get('code', '')
        filename = data.get('filename', 'unknown')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Ensure code is a string
        if not isinstance(code, str):
            code = str(code)
        
        analyzer = StaticAnalyzer()
        results = analyzer.analyze_code(code, filename)
        
        # Save to database if user is authenticated
        user_id = session.get('user_id')
        if user_id:
            try:
                db.save_analysis_result(user_id, 'static', filename, code, results)
            except Exception as e:
                print(f"Warning: Could not save to database: {e}")
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/analyze/dynamic', methods=['POST'])
def analyze_dynamic():
    """Dynamic analysis endpoint"""
    try:
        data = request.json
        code = data.get('code', '')
        filename = data.get('filename', 'unknown')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        analyzer = DynamicAnalyzer()
        results = analyzer.analyze_code(code, filename)
        
        # Save to database if user is authenticated
        user_id = session.get('user_id')
        if user_id:
            try:
                db.save_analysis_result(user_id, 'dynamic', filename, code, results)
            except Exception as e:
                print(f"Warning: Could not save to database: {e}")
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/analyze/hybrid', methods=['POST'])
def analyze_hybrid():
    """Hybrid analysis endpoint"""
    try:
        data = request.json
        code = data.get('code', '')
        filename = data.get('filename', 'unknown')
        
        if not code:
            return jsonify({'error': 'No code provided'}), 400
        
        # Ensure code is a string
        if not isinstance(code, str):
            code = str(code)
        
        # Run both analyses
        static_analyzer = StaticAnalyzer()
        dynamic_analyzer = DynamicAnalyzer()
        static_results = static_analyzer.analyze_code(code, filename)
        dynamic_results = dynamic_analyzer.analyze_code(code, filename)
        
        # Correlate results
        hybrid_analyzer = HybridAnalyzer()
        correlated_results = hybrid_analyzer.correlate_results(static_results, dynamic_results)
        
        # Save to database if user is authenticated
        user_id = session.get('user_id')
        if user_id:
            try:
                db.save_analysis_result(user_id, 'hybrid', filename, code, correlated_results)
            except Exception as e:
                print(f"Warning: Could not save to database: {e}")
        
        return jsonify({
            'success': True,
            'results': correlated_results,
            'static_count': len(static_results),
            'dynamic_count': len(dynamic_results),
            'correlated_count': len(correlated_results),
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/results', methods=['GET'])
def get_results():
    """Get saved analysis results for authenticated user"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        
        analysis_type = request.args.get('type', None)
        limit = int(request.args.get('limit', 50))
        
        results = db.get_user_analysis_results(user_id, analysis_type, limit)
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/results/<int:result_id>', methods=['GET'])
def get_result_by_id(result_id):
    """Get a specific analysis result"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        
        result = db.get_analysis_result_by_id(result_id)
        if not result:
            return jsonify({'success': False, 'error': 'Result not found'}), 404
        
        # Check if user owns this result
        if result['user_id'] != user_id:
            return jsonify({'success': False, 'error': 'Unauthorized'}), 403
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/results/<int:result_id>', methods=['DELETE'])
def delete_result(result_id):
    """Delete an analysis result"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        
        deleted = db.delete_analysis_result(result_id, user_id)
        if deleted:
            return jsonify({'success': True, 'message': 'Result deleted successfully'})
        else:
            return jsonify({'success': False, 'error': 'Result not found or unauthorized'}), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get analysis statistics"""
    try:
        user_id = session.get('user_id')
        stats = db.get_statistics(user_id)
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/analyze/file', methods=['POST'])
def analyze_file():
    """Analyze uploaded file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read file content
        content = file.read().decode('utf-8')
        filename = file.filename
        
        # Determine analysis type
        analysis_type = request.form.get('type', 'static')
        
        if analysis_type == 'static':
            analyzer = StaticAnalyzer()
            results = analyzer.analyze_code(content, filename)
        elif analysis_type == 'dynamic':
            analyzer = DynamicAnalyzer()
            results = analyzer.analyze_code(content, filename)
        elif analysis_type == 'hybrid':
            static_analyzer = StaticAnalyzer()
            dynamic_analyzer = DynamicAnalyzer()
            static_results = static_analyzer.analyze_code(content, filename)
            dynamic_results = dynamic_analyzer.analyze_code(content, filename)
            hybrid_analyzer = HybridAnalyzer()
            results = hybrid_analyzer.correlate_results(static_results, dynamic_results)
        else:
            return jsonify({'error': 'Invalid analysis type'}), 400
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results),
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

if __name__ == '__main__':
    print("🚀 Starting Bug Detection Framework API Server...")
    print("📍 API running at http://localhost:5000")
    print("📚 API Documentation:")
    print("   - GET  /api/health - Health check")
    print("   - POST /api/analyze/static - Static analysis")
    print("   - POST /api/analyze/dynamic - Dynamic analysis")
    print("   - POST /api/analyze/hybrid - Hybrid analysis")
    print("   - POST /api/analyze/file - File analysis")
    app.run(debug=True, port=5000)

