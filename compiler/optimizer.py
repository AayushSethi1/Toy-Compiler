class Optimizer:
    """
    Optimizer for intermediate code.
    Implements basic optimizations.
    """
    
    def __init__(self, intermediate_code):
        self.code = intermediate_code
        self.optimized_code = []
    
    def optimize(self):
        """
        Apply optimizations to the intermediate code.
        Returns the optimized code.
        """
        self.optimized_code = self.code.get_code().copy()
        
        # Apply optimizations
        self._constant_folding()
        self._dead_code_elimination()
        self._constant_propagation()
        
        # Create a new IntermediateCode object with the optimized code
        from compiler.intermediate_code import IntermediateCode
        result = IntermediateCode()
        result.code = self.optimized_code
        result.temp_counter = self.code.temp_counter
        result.label_counter = self.code.label_counter
        
        return result
    
    def _constant_folding(self):
        """
        Constant folding: evaluate constant expressions at compile time.
        Example: t0 = 2 + 3 => t0 = 5
        """
        # Map of temps to their constant values
        constants = {}
        
        for i, (op, arg1, arg2, result) in enumerate(self.optimized_code):
            if op == 'const':
                constants[result] = arg1
                continue
            
            # Check if binary operation with constants
            if op in ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', '&&', '||'] and \
               isinstance(arg1, (int, float)) and isinstance(arg2, (int, float)):
                try:
                    # Perform the operation
                    value = self._evaluate_op(op, arg1, arg2)
                    self.optimized_code[i] = ('const', value, None, result)
                    constants[result] = value
                except Exception:
                    # Skip optimization if evaluation fails
                    pass
            
            # Check if binary operation with constant variables
            elif op in ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', '&&', '||'] and \
                 arg1 in constants and arg2 in constants:
                try:
                    # Perform the operation
                    left_val = constants[arg1]
                    right_val = constants[arg2]
                    if isinstance(left_val, (int, float)) and isinstance(right_val, (int, float)):
                        value = self._evaluate_op(op, left_val, right_val)
                        self.optimized_code[i] = ('const', value, None, result)
                        constants[result] = value
                except Exception:
                    # Skip optimization if evaluation fails
                    pass
    
    def _dead_code_elimination(self):
        """
        Dead code elimination: remove code that has no effect.
        """
        # TODO: Implement dead code elimination
        pass
    
    def _constant_propagation(self):
        """
        Constant propagation: replace variables with their constant values.
        """
        # Map of variables to their constant values
        constants = {}
        
        for i, (op, arg1, arg2, result) in enumerate(self.optimized_code):
            # If assigning a constant to a variable
            if op == '=' and isinstance(arg1, (int, float, str, bool)):
                constants[result] = arg1
            
            # If assigning a constant variable to another variable
            elif op == '=' and arg1 in constants:
                constants[result] = constants[arg1]
                self.optimized_code[i] = ('=', constants[arg1], None, result)
            
            # Replace variables with known constants in expressions
            else:
                if isinstance(arg1, str) and arg1 in constants:
                    self.optimized_code[i] = (op, constants[arg1], arg2, result)
                if isinstance(arg2, str) and arg2 in constants:
                    self.optimized_code[i] = (op, arg1, constants[arg2], result)
    
    def _evaluate_op(self, op, left, right):
        """
        Evaluate a binary operation at compile time.
        """
        if op == '+':
            return left + right
        elif op == '-':
            return left - right
        elif op == '*':
            return left * right
        elif op == '/':
            return left / right
        elif op == '%':
            return left % right
        elif op == '==':
            return left == right
        elif op == '!=':
            return left != right
        elif op == '<':
            return left < right
        elif op == '>':
            return left > right
        elif op == '<=':
            return left <= right
        elif op == '>=':
            return left >= right
        elif op == '&&':
            return left and right
        elif op == '||':
            return left or right
        
        # For unknown operators, just return the left operand
        return left
