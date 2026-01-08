class CodeGenerator:
    """
    Code generator for translating intermediate code to target code.
    Generates Python bytecode as target code.
    """
    
    def __init__(self, intermediate_code):
        self.code = intermediate_code.get_code()
        self.target_code = []
        self.functions = {}
        self.current_function = None
        self.indent_level = 0
    
    def generate(self):
        """
        Generate target code from the intermediate code.
        Returns the generated code as a string.
        """
        # Generate Python code for each instruction
        for i, (op, arg1, arg2, result) in enumerate(self.code):
            line = self._generate_instruction(op, arg1, arg2, result)
            if line:
                self.target_code.append(line)
        
        return "\n".join(self.target_code)
    
    def _generate_instruction(self, op, arg1, arg2, result):
        """
        Generate Python code for a single instruction.
        """
        indent = "    " * self.indent_level
        
        # Labels become function definitions or simple comments
        if op == 'label':
            if arg1.startswith('function_'):
                func_name = arg1[9:]  # Remove 'function_' prefix
                self.current_function = func_name
                self.functions[func_name] = True
                self.indent_level = 1
                return f"def {func_name}(*args):"
            else:
                return f"# {arg1}"
        
        # Function calls
        elif op == 'call':
            args = []
            for i in range(arg2):
                args.append(f"args[{i}]")
            return f"{indent}{result} = {arg1}({', '.join(args)})"
        
        # Return statements
        elif op == 'return':
            if arg1 is not None:
                return f"{indent}return {arg1}"
            else:
                return f"{indent}return None"
        
        # Parameter passing
        elif op == 'param':
            # This is handled by the call instruction
            return None
        
        # Print statements
        elif op == 'print':
            return f"{indent}print({arg1})"
        
        # Assignment
        elif op == '=':
            return f"{indent}{result} = {arg1}"
        
        # Constants
        elif op == 'const':
            if isinstance(arg1, str):
                return f"{indent}{result} = \"{arg1}\""
            else:
                return f"{indent}{result} = {arg1}"
        
        # Goto statements
        elif op == 'goto':
            return f"{indent}# goto {arg1}"
        
        # Conditional jumps
        elif op == 'if_goto':
            return f"{indent}if {arg1}: pass  # goto {arg2}"
        elif op == 'if_false_goto':
            return f"{indent}if not {arg1}: pass  # goto {arg2}"
        
        # Halt instruction
        elif op == 'halt':
            return "# halt"
        
        # Binary operations
        elif op in ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=']:
            return f"{indent}{result} = {arg1} {op} {arg2}"
        elif op == '&&':
            return f"{indent}{result} = {arg1} and {arg2}"
        elif op == '||':
            return f"{indent}{result} = {arg1} or {arg2}"
        
        # Unary operations
        elif op == '!':
            return f"{indent}{result} = not {arg1}"
        
        return f"{indent}# Unknown operation: {op}, {arg1}, {arg2}, {result}"
    
    def _format_value(self, value):
        """
        Format a value for use in the generated code.
        """
        if isinstance(value, str):
            # If it's a string literal, add quotes
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                return value
            return f"\"{value}\""
        return str(value)
