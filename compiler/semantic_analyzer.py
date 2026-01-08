from compiler.symbol_table import SymbolTable, Symbol
from compiler.error_handler import ErrorHandler
from compiler.ast import (
    Program, Block, VarDeclaration, Type, BinaryOp, UnaryOp,
    IfStatement, WhileStatement, ForStatement, FunctionDeclaration,
    FunctionCall, ReturnStatement, PrintStatement, Assignment,
    Variable, Constant
)

class SemanticAnalyzer:
    """
    Semantic analyzer for the toy language.
    Performs type checking, symbol table management, and other semantic checks.
    """
    
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.error_handler = ErrorHandler()
        self.current_function = None
    
    def analyze(self, ast):
        """
        Analyze the AST for semantic errors.
        Returns True if no errors, False otherwise.
        """
        self.visit(ast)
        return not self.error_handler.has_errors()
    
    def visit(self, node):
        """Visit a node."""
        method_name = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        self.error_handler.log_error(f"No visit_{node.__class__.__name__} method")
    
    def visit_Program(self, node):
        """Visit a program node."""
        self.symbol_table.enter_scope()
        self.visit(node.block)
        self.symbol_table.exit_scope()
        return None
    
    def visit_Block(self, node):
        """Visit a block node."""
        for statement in node.statements:
            self.visit(statement)
        return None
    
    def visit_VarDeclaration(self, node):
        """Visit a variable declaration node."""
        # Check if variable already exists in current scope
        if self.symbol_table.lookup_in_current_scope(node.name):
            self.error_handler.log_error(f"Variable '{node.name}' already declared in this scope")
            return None
        
        # Add variable to symbol table
        var_type = node.type_node.name
        self.symbol_table.insert(node.name, Symbol(node.name, var_type, 'variable'))
        
        # Check initial value if provided
        if node.initial_value:
            value_type = self.visit(node.initial_value)
            if value_type != var_type and not self._can_assign(value_type, var_type):
                self.error_handler.log_error(f"Type mismatch in variable declaration: '{node.name}' is {var_type}, but got {value_type}")
        
        return var_type
    
    def visit_BinaryOp(self, node):
        """Visit a binary operation node."""
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)
        
        # Skip type checking if either operand has errors
        if left_type == 'error' or right_type == 'error':
            return 'error'
        
        # Arithmetic operators
        if node.op in ['+', '-', '*', '/', '%']:
            if left_type not in ['int', 'float'] or right_type not in ['int', 'float']:
                self.error_handler.log_error(f"Operator '{node.op}' requires numeric operands, got {left_type} and {right_type}")
                return 'error'
            
            # If either operand is float, result is float
            if left_type == 'float' or right_type == 'float':
                return 'float'
            return 'int'
        
        # Comparisons
        elif node.op in ['==', '!=', '<', '>', '<=', '>=']:
            if left_type != right_type and not (left_type in ['int', 'float'] and right_type in ['int', 'float']):
                self.error_handler.log_error(f"Cannot compare {left_type} and {right_type}")
                return 'error'
            return 'boolean'
        
        # Logical operators
        elif node.op in ['&&', '||']:
            if left_type != 'boolean' or right_type != 'boolean':
                self.error_handler.log_error(f"Operator '{node.op}' requires boolean operands, got {left_type} and {right_type}")
                return 'error'
            return 'boolean'
        
        self.error_handler.log_error(f"Unknown binary operator: {node.op}")
        return 'error'
    
    def visit_UnaryOp(self, node):
        """Visit a unary operation node."""
        expr_type = self.visit(node.expr)
        
        if node.op in ['+', '-']:
            if expr_type not in ['int', 'float']:
                self.error_handler.log_error(f"Unary operator '{node.op}' requires numeric operand, got {expr_type}")
                return 'error'
            return expr_type
        
        elif node.op == '!':
            if expr_type != 'boolean':
                self.error_handler.log_error(f"Unary operator '!' requires boolean operand, got {expr_type}")
                return 'error'
            return 'boolean'
        
        self.error_handler.log_error(f"Unknown unary operator: {node.op}")
        return 'error'
    
    def visit_IfStatement(self, node):
        """Visit an if statement node."""
        cond_type = self.visit(node.condition)
        if cond_type != 'boolean':
            self.error_handler.log_error(f"If condition must be boolean, got {cond_type}")
        
        self.symbol_table.enter_scope()
        self.visit(node.then_block)
        self.symbol_table.exit_scope()
        
        if node.else_block:
            self.symbol_table.enter_scope()
            self.visit(node.else_block)
            self.symbol_table.exit_scope()
        
        return None
    
    def visit_WhileStatement(self, node):
        """Visit a while statement node."""
        cond_type = self.visit(node.condition)
        if cond_type != 'boolean':
            self.error_handler.log_error(f"While condition must be boolean, got {cond_type}")
        
        self.symbol_table.enter_scope()
        self.visit(node.block)
        self.symbol_table.exit_scope()
        
        return None
    
    def visit_ForStatement(self, node):
        """Visit a for statement node."""
        self.symbol_table.enter_scope()
        
        # Initialize
        self.visit(node.init)
        
        # Condition
        cond_type = self.visit(node.condition)
        if cond_type != 'boolean':
            self.error_handler.log_error(f"For loop condition must be boolean, got {cond_type}")
        
        # Update
        self.visit(node.update)
        
        # Block
        self.visit(node.block)
        
        self.symbol_table.exit_scope()
        
        return None
    
    def visit_FunctionDeclaration(self, node):
        """Visit a function declaration node."""
        # Check if function already exists
        if self.symbol_table.lookup_in_current_scope(node.name):
            self.error_handler.log_error(f"Function '{node.name}' already declared in this scope")
            return None
        
        # Create function symbol with parameter types
        param_types = []
        for param in node.params:
            param_types.append(param.type_node.name)
        
        return_type = node.return_type.name
        self.symbol_table.insert(node.name, Symbol(node.name, return_type, 'function', param_types))
        
        # Enter function body
        self.symbol_table.enter_scope()
        self.current_function = node.name
        
        # Add parameters to symbol table
        for param in node.params:
            self.visit(param)
        
        # Visit function body
        self.visit(node.block)
        
        # Exit function body
        self.current_function = None
        self.symbol_table.exit_scope()
        
        return None
    
    def visit_FunctionCall(self, node):
        """Visit a function call node."""
        # Handle built-in functions
        if node.name == 'print':
            # Print can take any expression type
            if len(node.args) == 1:
                self.visit(node.args[0])
            return 'void'
        
        # Check if function exists
        func_symbol = self.symbol_table.lookup(node.name)
        if not func_symbol:
            self.error_handler.log_error(f"Undefined function: {node.name}")
            return 'int'  # Return default type to continue analysis
        
        if func_symbol.kind != 'function':
            self.error_handler.log_error(f"'{node.name}' is not a function")
            return 'int'
        
        # Check number of arguments
        if len(node.args) != len(func_symbol.param_types):
            self.error_handler.log_error(f"Function '{node.name}' expects {len(func_symbol.param_types)} arguments, got {len(node.args)}")
            return func_symbol.type_
        
        # Check argument types
        for i, arg in enumerate(node.args):
            arg_type = self.visit(arg)
            param_type = func_symbol.param_types[i]
            
            # Skip type checking if types are None or 'error' (from previous errors)
            if arg_type is None or arg_type == 'error':
                pass  # Skip type checking if there were previous errors
            elif arg_type != param_type and not self._can_assign(arg_type, param_type):
                self.error_handler.log_error(f"Type mismatch in argument {i+1} of function '{node.name}': expected {param_type}, got {arg_type}")
        
        return func_symbol.type_
    
    def visit_ReturnStatement(self, node):
        """Visit a return statement node."""
        if not self.current_function:
            self.error_handler.log_error("Return statement outside of function")
            return None
        
        func_symbol = self.symbol_table.lookup(self.current_function)
        if func_symbol is None:
            # Shouldn't happen, but just in case
            self.error_handler.log_error(f"Internal error: Function '{self.current_function}' not found in symbol table")
            return None
            
        expected_type = func_symbol.type_
        
        if node.expr:
            actual_type = self.visit(node.expr)
            # Skip type checking if types are None or 'error' (from previous errors)
            if actual_type is None or actual_type == 'error':
                pass  # Skip type checking if there were previous errors
            elif actual_type != expected_type and not self._can_assign(actual_type, expected_type):
                self.error_handler.log_error(f"Function '{self.current_function}' should return {expected_type}, got {actual_type}")
        elif expected_type != 'void':
            self.error_handler.log_error(f"Function '{self.current_function}' should return {expected_type}")
        
        return None
    
    def visit_PrintStatement(self, node):
        """Visit a print statement node."""
        # Print can take any expression type
        expr_type = self.visit(node.expr)
        # We don't need to validate the type for print statements
        # since any type can be printed
        return None
    
    def visit_Assignment(self, node):
        """Visit an assignment node."""
        # Check if variable exists
        var_symbol = self.symbol_table.lookup(node.target)
        if not var_symbol:
            self.error_handler.log_error(f"Undefined variable: {node.target}")
            return None
        
        if var_symbol.kind != 'variable':
            self.error_handler.log_error(f"Cannot assign to '{node.target}' (not a variable)")
            return None
        
        # Check assignment type compatibility
        value_type = self.visit(node.value)
        var_type = var_symbol.type_
        
        # Skip type checking if types are None or 'error' (from previous errors)
        if value_type is None or value_type == 'error' or var_type is None:
            pass  # Skip type checking if there were previous errors
        elif value_type != var_type and not self._can_assign(value_type, var_type):
            self.error_handler.log_error(f"Type mismatch in assignment: '{node.target}' is {var_type}, assigned value is {value_type}")
        
        return None
    
    def visit_Variable(self, node):
        """Visit a variable node."""
        var_symbol = self.symbol_table.lookup(node.name)
        if not var_symbol:
            # Note: This is an error, but we'll continue analysis
            self.error_handler.log_error(f"Undefined variable: {node.name}")
            # Return a special error type to allow analysis to continue
            return 'error'
        
        if var_symbol.kind != 'variable':
            self.error_handler.log_error(f"'{node.name}' is not a variable")
            return 'error'
        
        return var_symbol.type_
    
    def visit_Constant(self, node):
        """Visit a constant node."""
        # Map the type name properly
        if node.type_name == 'int':
            return 'int'
        elif node.type_name == 'float':
            return 'float'
        elif node.type_name == 'string':
            return 'string'
        elif node.type_name == 'boolean':
            return 'boolean'
        else:
            return node.type_name
    
    def visit_Type(self, node):
        """Visit a type node."""
        # Just return the type name
        return node.name
    
    def _can_assign(self, from_type, to_type):
        """
        Check if a value of type 'from_type' can be assigned to a variable of type 'to_type'.
        """
        # Allow int -> float conversion
        if from_type == 'int' and to_type == 'float':
            return True
        return False
