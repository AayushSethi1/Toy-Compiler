class ASTNode:
    """Base class for all AST nodes"""
    def __init__(self):
        self.line_number = None
        self.column = None

class Program(ASTNode):
    """Program node representing the entire program"""
    def __init__(self, name, block):
        super().__init__()
        self.name = name
        self.block = block
    
    def __str__(self):
        return f"Program(name={self.name}, block={self.block})"

class Block(ASTNode):
    """Block node representing a sequence of statements"""
    def __init__(self, statements):
        super().__init__()
        self.statements = statements
    
    def __str__(self):
        return f"Block(statements={self.statements})"

class VarDeclaration(ASTNode):
    """Variable declaration node"""
    def __init__(self, name, type_node, initial_value):
        super().__init__()
        self.name = name
        self.type_node = type_node
        self.initial_value = initial_value
    
    def __str__(self):
        return f"VarDeclaration(name={self.name}, type={self.type_node}, initial_value={self.initial_value})"

class Type(ASTNode):
    """Type node"""
    def __init__(self, name):
        super().__init__()
        self.name = name
    
    def __str__(self):
        return f"Type(name={self.name})"

class BinaryOp(ASTNode):
    """Binary operation node"""
    def __init__(self, op, left, right):
        super().__init__()
        self.op = op
        self.left = left
        self.right = right
    
    def __str__(self):
        return f"BinaryOp(op={self.op}, left={self.left}, right={self.right})"

class UnaryOp(ASTNode):
    """Unary operation node"""
    def __init__(self, op, expr):
        super().__init__()
        self.op = op
        self.expr = expr
    
    def __str__(self):
        return f"UnaryOp(op={self.op}, expr={self.expr})"

class IfStatement(ASTNode):
    """If statement node"""
    def __init__(self, condition, then_block, else_block):
        super().__init__()
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block
    
    def __str__(self):
        return f"IfStatement(condition={self.condition}, then_block={self.then_block}, else_block={self.else_block})"

class WhileStatement(ASTNode):
    """While statement node"""
    def __init__(self, condition, block):
        super().__init__()
        self.condition = condition
        self.block = block
    
    def __str__(self):
        return f"WhileStatement(condition={self.condition}, block={self.block})"

class ForStatement(ASTNode):
    """For statement node"""
    def __init__(self, init, condition, update, block):
        super().__init__()
        self.init = init
        self.condition = condition
        self.update = update
        self.block = block
    
    def __str__(self):
        return f"ForStatement(init={self.init}, condition={self.condition}, update={self.update}, block={self.block})"

class FunctionDeclaration(ASTNode):
    """Function declaration node"""
    def __init__(self, name, params, return_type, block):
        super().__init__()
        self.name = name
        self.params = params
        self.return_type = return_type
        self.block = block
    
    def __str__(self):
        return f"FunctionDeclaration(name={self.name}, params={self.params}, return_type={self.return_type}, block={self.block})"

class FunctionCall(ASTNode):
    """Function call node"""
    def __init__(self, name, args):
        super().__init__()
        self.name = name
        self.args = args
    
    def __str__(self):
        return f"FunctionCall(name={self.name}, args={self.args})"

class ReturnStatement(ASTNode):
    """Return statement node"""
    def __init__(self, expr):
        super().__init__()
        self.expr = expr
    
    def __str__(self):
        return f"ReturnStatement(expr={self.expr})"

class PrintStatement(ASTNode):
    """Print statement node"""
    def __init__(self, expr):
        super().__init__()
        self.expr = expr
    
    def __str__(self):
        return f"PrintStatement(expr={self.expr})"

class Assignment(ASTNode):
    """Assignment node"""
    def __init__(self, target, value):
        super().__init__()
        self.target = target
        self.value = value
    
    def __str__(self):
        return f"Assignment(target={self.target}, value={self.value})"

class Variable(ASTNode):
    """Variable node"""
    def __init__(self, name):
        super().__init__()
        self.name = name
    
    def __str__(self):
        return f"Variable(name={self.name})"

class Constant(ASTNode):
    """Constant node"""
    def __init__(self, value, type_name):
        super().__init__()
        self.value = value
        self.type_name = type_name
    
    def __str__(self):
        return f"Constant(value={self.value}, type={self.type_name})"
