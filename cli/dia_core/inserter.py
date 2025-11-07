"""
Inserter module - Uses LibCST to safely insert checks into Python source
"""
from typing import List, Optional, Sequence
import libcst as cst
from libcst import matchers as m


def check_markers_exist(source: str, func_name: str) -> bool:
    """Check if DIA markers already exist for this function"""
    marker = f"# DIA-BEGIN:{func_name}"
    return marker in source


def needs_logging_import(checks: List[str]) -> bool:
    """Check if any of the checks use logging"""
    return any('logging.' in line for line in checks)


def split_checks(checks: List[str]) -> tuple[List[str], List[str]]:
    """
    Split checks into PRECHECK and POSTCHECK groups.
    
    Returns:
        (prechecks, postchecks) - each is a list of lines including comments
    """
    prechecks = []
    postchecks = []
    current_list = prechecks
    
    for line in checks:
        if line.startswith('# POSTCHECK:'):
            current_list = postchecks
        current_list.append(line)
    
    return prechecks, postchecks


class CheckInserter(cst.CSTTransformer):
    """LibCST transformer to insert defensive checks"""
    
    def __init__(self, func_name: str, checks: List[str], force: bool = False):
        self.func_name = func_name
        self.checks = checks
        self.force = force
        self.target_class = None
        self.target_method = None
        self.modified = False
        
        # Parse function selector
        if '.' in func_name:
            self.target_class, self.target_method = func_name.split('.', 1)
        else:
            self.target_method = func_name
        
        # Split checks into pre and post
        self.prechecks, self.postchecks = split_checks(checks)
    
    def _is_target_function(self, node: cst.FunctionDef) -> bool:
        """Check if this is the function we're targeting"""
        return node.name.value == self.target_method
    
    def _create_check_block(self, checks: List[str], func_name: str) -> List[cst.SimpleStatementLine]:
        """Create a block of check statements from string lines"""
        statements = []
        
        # Add begin marker
        marker_begin = cst.EmptyLine(
            whitespace=cst.SimpleWhitespace(""),
            comment=cst.Comment(f"# DIA-BEGIN:{func_name}")
        )
        statements.append(cst.SimpleStatementLine(
            body=[cst.Pass()],
            leading_lines=[marker_begin],
            trailing_whitespace=cst.TrailingWhitespace()
        ))
        
        # Add each check line
        for line in checks:
            if line.startswith('#'):
                # Comment line
                comment_line = cst.EmptyLine(
                    whitespace=cst.SimpleWhitespace("    "),
                    comment=cst.Comment(line)
                )
                # Attach to a pass statement
                statements.append(cst.SimpleStatementLine(
                    body=[cst.Pass()],
                    leading_lines=[comment_line],
                    trailing_whitespace=cst.TrailingWhitespace()
                ))
            else:
                # Code line - parse it
                try:
                    parsed = cst.parse_statement(line)
                    statements.append(parsed)
                except Exception:
                    # If parsing fails, add as comment
                    comment_line = cst.EmptyLine(
                        whitespace=cst.SimpleWhitespace("    "),
                        comment=cst.Comment(f"# {line}")
                    )
                    statements.append(cst.SimpleStatementLine(
                        body=[cst.Pass()],
                        leading_lines=[comment_line],
                        trailing_whitespace=cst.TrailingWhitespace()
                    ))
        
        # Add end marker
        marker_end = cst.EmptyLine(
            whitespace=cst.SimpleWhitespace(""),
            comment=cst.Comment(f"# DIA-END:{func_name}")
        )
        statements.append(cst.SimpleStatementLine(
            body=[cst.Pass()],
            leading_lines=[marker_end],
            trailing_whitespace=cst.TrailingWhitespace()
        ))
        
        return statements
    
    def _insert_prechecks(self, body: Sequence[cst.BaseStatement]) -> Sequence[cst.BaseStatement]:
        """Insert PRECHECK block at the start of function body (after docstring)"""
        if not self.prechecks:
            return body
        
        new_body = list(body)
        insert_pos = 0
        
        # Skip docstring if present
        if (len(new_body) > 0 and 
            isinstance(new_body[0], cst.SimpleStatementLine) and
            len(new_body[0].body) > 0 and
            isinstance(new_body[0].body[0], cst.Expr) and
            isinstance(new_body[0].body[0].value, cst.SimpleString)):
            insert_pos = 1
        
        # Create precheck block
        precheck_stmts = self._create_check_block(self.prechecks, self.func_name)
        
        # Insert at position
        new_body[insert_pos:insert_pos] = precheck_stmts
        
        return new_body
    
    def _insert_postchecks_before_return(self, node: cst.Return) -> cst.BaseStatement:
        """Insert POSTCHECK block before a return statement"""
        if not self.postchecks:
            return node
        
        # Create postcheck block
        postcheck_stmts = self._create_check_block(self.postchecks, self.func_name)
        
        # We can't directly insert before return in a transformer
        # Instead, we'll handle this in leave_FunctionDef by wrapping returns
        return node
    
    def leave_FunctionDef(
        self, original_node: cst.FunctionDef, updated_node: cst.FunctionDef
    ) -> cst.FunctionDef:
        """Transform function definitions to add checks"""
        if not self._is_target_function(updated_node):
            return updated_node
        
        # Insert prechecks
        new_body = self._insert_prechecks(updated_node.body.body)
        
        # For postchecks, we need to find return statements
        # This is simplified - a full implementation would walk the tree
        # For MVP, we'll add postchecks before the last statement if it's a return
        if self.postchecks and len(new_body) > 0:
            last_stmt = new_body[-1]
            if isinstance(last_stmt, cst.SimpleStatementLine):
                for stmt in last_stmt.body:
                    if isinstance(stmt, cst.Return):
                        # Insert postchecks before return
                        postcheck_stmts = self._create_check_block(self.postchecks, self.func_name)
                        new_body[-1:-1] = postcheck_stmts
                        break
        
        self.modified = True
        
        return updated_node.with_changes(
            body=updated_node.body.with_changes(body=new_body)
        )
    
    def leave_ClassDef(
        self, original_node: cst.ClassDef, updated_node: cst.ClassDef
    ) -> cst.ClassDef:
        """Handle class definitions when targeting a method"""
        if self.target_class and updated_node.name.value == self.target_class:
            # We're inside the target class, continue processing
            return updated_node
        return updated_node


def insert_checks(source: str, func_name: str, checks: List[str], force: bool = False) -> str:
    """
    Insert defensive checks into a Python source file.
    
    Args:
        source: Original Python source code
        func_name: Function name (or Class.method)
        checks: List of check lines to insert
        force: Force insertion even if markers exist
        
    Returns:
        Modified source code
    """
    # Parse source
    try:
        tree = cst.parse_module(source)
    except Exception as e:
        raise ValueError(f"Failed to parse source: {e}")
    
    # Transform tree
    transformer = CheckInserter(func_name, checks, force)
    modified_tree = tree.visit(transformer)
    
    if not transformer.modified:
        raise ValueError(f"Function '{func_name}' not found in source")
    
    # Add logging import if needed
    modified_source = modified_tree.code
    if needs_logging_import(checks) and 'import logging' not in source:
        modified_source = add_logging_import(modified_source)
    
    return modified_source


def add_logging_import(source: str) -> str:
    """
    Add 'import logging' to source in the correct location.
    Should be after: shebang, encoding, module docstring, __future__ imports
    """
    lines = source.split('\n')
    insert_pos = 0
    
    # Skip shebang
    if lines and lines[0].startswith('#!'):
        insert_pos = 1
    
    # Skip encoding declaration
    if insert_pos < len(lines) and 'coding' in lines[insert_pos]:
        insert_pos += 1
    
    # Skip module docstring
    if insert_pos < len(lines):
        stripped = lines[insert_pos].strip()
        if stripped.startswith('"""') or stripped.startswith("'''"):
            quote = '"""' if '"""' in stripped else "'''"
            if stripped.count(quote) == 1:  # Multi-line docstring
                insert_pos += 1
                while insert_pos < len(lines) and quote not in lines[insert_pos]:
                    insert_pos += 1
                insert_pos += 1
            else:
                insert_pos += 1
    
    # Skip __future__ imports
    while insert_pos < len(lines) and 'from __future__' in lines[insert_pos]:
        insert_pos += 1
    
    # Skip blank lines
    while insert_pos < len(lines) and not lines[insert_pos].strip():
        insert_pos += 1
    
    # Insert import
    lines.insert(insert_pos, 'import logging')
    
    return '\n'.join(lines)
