from compiler.ast import (
    Program, Block, VarDeclaration, Type, BinaryOp, UnaryOp,
    IfStatement, WhileStatement, ForStatement, FunctionDeclaration,
    FunctionCall, ReturnStatement, PrintStatement, Assignment,
    Variable, Constant
)

class IntermediateCode:
    """
    Intermediate code representation.
    Represents three-address code instructions.
    """
    def __init__(self):
        self.code = []
        self.temp_counter = 0
        self.label_counter = 0
    
    def generate_temp(self):
        """Generate a new temporary variable."""
        self.temp_counter += 1
        return f"t{self.temp_counter-1}"
    
    def generate_label(self):
        """Generate a new label."""
        self.label_counter += 1
        return f"L{self.label_counter-1}"
    
    def add_instruction(self, op, arg1=None, arg2=None, result=None):
        """Add a three-address code instruction."""
        self.code.append((op, arg1, arg2, result))
    
    def get_code(self):
        """Get the generated intermediate code."""
        return self.code
    
    def __str__(self):
        """String representation of the intermediate code."""
        lines = []
        for i, (op, arg1, arg2, result) in enumerate(self.code):
            if op == 'label':
                lines.append(f"{arg1}:")
            elif op == 'goto':
                lines.append(f"    goto {arg1}")
            elif op == 'if_false_goto':
                lines.append(f"    if {arg1} == false goto {arg2}")
            elif op == 'param':
                lines.append(f"    param {arg1}")
            elif op == 'call':
                lines.append(f"    {result} = call {arg1}({arg2})")
            elif op == 'return':
                if arg1:
                    lines.append(f"    return {arg1}")
                else:
                    lines.append(f"    return")
            elif op == 'print':
                lines.append(f"    print {arg1}")
            elif op == 'const':
                lines.append(f"    {result} = {arg1}")
            elif op == '=':
                lines.append(f"    {result} = {arg1}")
            elif op in ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', '&&', '||']:
                lines.append(f"    {result} = {arg1} {op} {arg2}")
            elif op in ['!', '+', '-']:
                lines.append(f"    {result} = {op}{arg1}")
            elif op == 'halt':
                lines.append(f"    halt")
            else:
                lines.append(f"    {result} = {op}({arg1}, {arg2})")
        return '\n'.join(lines)

class IntermediateCodeGenerator:
    """
    Generator for intermediate code from AST.
    """
    def __init__(self):
        self.code = IntermediateCode()
        self.current_function = None
    
    def generate(self, ast):
        """Generate intermediate code from AST."""
        self.visit(ast)
        return self.code
    
    def visit(self, node):
        """Visit a node."""
        method_name = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)
    
    def generic_visit(self, node):
        """Called if no explicit visitor function exists for a node."""
        raise Exception(f"No visit_{node.__class__.__name__} method")
    
    def visit_Program(self, node):
        """Visit a program node."""
        self.visit(node.block)
        # Add a halt instruction at the end
        self.code.add_instruction('halt')
    
    def visit_Block(self, node):
        """Visit a block node."""
        for statement in node.statements:
            self.visit(statement)
    
    def visit_VarDeclaration(self, node):
        """Visit a variable declaration node."""
        if node.initial_value:
            value = self.visit(node.initial_value)
            if value is not None:
                self.code.add_instruction('=', value, None, node.name)
            else:
                # Handle null values
                temp = self.code.generate_temp()
                self.code.add_instruction('const', 0, None, temp)
                self.code.add_instruction('=', temp, None, node.name)
    
    def visit_BinaryOp(self, node):
        """Visit a binary operation node."""
        left = self.visit(node.left)
        right = self.visit(node.right)
        
        # Handle null values that might result from errors
        if left is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            left = temp
            
        if right is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            right = temp
        
        result = self.code.generate_temp()
        self.code.add_instruction(node.op, left, right, result)
        return result
    
    def visit_UnaryOp(self, node):
        """Visit a unary operation node."""
        expr = self.visit(node.expr)
        
        # Handle null value that might result from errors
        if expr is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            expr = temp
        
        result = self.code.generate_temp()
        self.code.add_instruction(node.op, expr, None, result)
        return result
    
    def visit_IfStatement(self, node):
        """Visit an if statement node."""
        condition = self.visit(node.condition)
        
        # Handle null condition
        if condition is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            condition = temp
            
        else_label = self.code.generate_label()
        end_label = self.code.generate_label()
        
        # If condition is false, jump to else or end
        self.code.add_instruction('if_false_goto', condition, else_label)
        
        # Then block
        self.visit(node.then_block)
        self.code.add_instruction('goto', end_label)
        
        # Else block (if present)
        self.code.add_instruction('label', else_label)
        if node.else_block:
            self.visit(node.else_block)
        
        # End label
        self.code.add_instruction('label', end_label)
    
    def visit_WhileStatement(self, node):
        """Visit a while statement node."""
        start_label = self.code.generate_label()
        end_label = self.code.generate_label()
        
        # Start label
        self.code.add_instruction('label', start_label)
        
        # Condition
        condition = self.visit(node.condition)
        
        # Handle null condition
        if condition is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            condition = temp
            
        self.code.add_instruction('if_false_goto', condition, end_label)
        
        # Block
        self.visit(node.block)
        
        # Jump back to start
        self.code.add_instruction('goto', start_label)
        
        # End label
        self.code.add_instruction('label', end_label)
    
    def visit_ForStatement(self, node):
        """Visit a for statement node."""
        # Initialization
        self.visit(node.init)
        
        start_label = self.code.generate_label()
        end_label = self.code.generate_label()
        
        # Start label
        self.code.add_instruction('label', start_label)
        
        # Condition
        condition = self.visit(node.condition)
        
        # Handle null condition
        if condition is None:
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            condition = temp
            
        self.code.add_instruction('if_false_goto', condition, end_label)
        
        # Block
        self.visit(node.block)
        
        # Update
        self.visit(node.update)
        
        # Jump back to start
        self.code.add_instruction('goto', start_label)
        
        # End label
        self.code.add_instruction('label', end_label)
    
    def visit_FunctionDeclaration(self, node):
        """Visit a function declaration node."""
        # Function label
        func_label = f"function_{node.name}"
        self.code.add_instruction('label', func_label)
        
        # Save current function
        old_function = self.current_function
        self.current_function = node.name
        
        # Visit function body
        self.visit(node.block)
        
        # Add a default return if none exists
        if node.return_type.name == 'void':
            self.code.add_instruction('return')
        
        # Restore current function
        self.current_function = old_function
    
    def visit_FunctionCall(self, node):
        """Visit a function call node."""
        # Handle built-in print function
        if node.name == 'print':
            if len(node.args) == 1:
                arg_value = self.visit(node.args[0])
                if arg_value is None:
                    temp = self.code.generate_temp()
                    self.code.add_instruction('const', 0, None, temp)
                    arg_value = temp
                self.code.add_instruction('print', arg_value)
            return None
        
        # For user-defined functions
        args_values = []
        for arg in node.args:
            arg_value = self.visit(arg)
            if arg_value is None:
                temp = self.code.generate_temp()
                self.code.add_instruction('const', 0, None, temp)
                arg_value = temp
            args_values.append(arg_value)
        
        # Call function  
        result = self.code.generate_temp()
        self.code.add_instruction('call', node.name, args_values, result)
        return result
    
    def visit_ReturnStatement(self, node):
        """Visit a return statement node."""
        if node.expr:
            value = self.visit(node.expr)
            if value is not None:
                self.code.add_instruction('return', value)
            else:
                # Handle null values from errors
                temp = self.code.generate_temp()
                self.code.add_instruction('const', 0, None, temp)
                self.code.add_instruction('return', temp)
        else:
            self.code.add_instruction('return')
    
    def visit_PrintStatement(self, node):
        """Visit a print statement node."""
        value = self.visit(node.expr)
        if value is not None:
            self.code.add_instruction('print', value)
        else:
            # If we couldn't get a value (due to an error), use a placeholder
            temp = self.code.generate_temp()
            self.code.add_instruction('const', "<error>", None, temp)
            self.code.add_instruction('print', temp)
    
    def visit_Assignment(self, node):
        """Visit an assignment node."""
        value = self.visit(node.value)
        if value is not None:
            self.code.add_instruction('=', value, None, node.target)
        else:
            # If we couldn't get a value (due to an error), use a placeholder
            temp = self.code.generate_temp()
            self.code.add_instruction('const', 0, None, temp)
            self.code.add_instruction('=', temp, None, node.target)
    
    def visit_Variable(self, node):
        """Visit a variable node."""
        return node.name
    
    def visit_Constant(self, node):
        """Visit a constant node."""
        # For constants, create a temporary and assign the value
        result = self.code.generate_temp()
        self.code.add_instruction('const', node.value, None, result)
        return result