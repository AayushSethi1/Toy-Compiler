import ply.lex as lex
from compiler.error_handler import ErrorHandler

class Lexer:
    """
    Lexical analyzer for the toy language.
    Defines tokens and regular expressions for lexical analysis.
    """
    
    # List of token names
    tokens = (
        # Keywords
        'PROGRAM', 'VAR', 'INTEGER', 'FLOAT', 'STRING', 'BOOLEAN', 'VOID',
        'IF', 'ELSE', 'WHILE', 'FOR', 'FUNCTION', 'RETURN', 'PRINT',
        'TRUE', 'FALSE',
        
        # Identifiers and literals
        'ID', 'INTEGER_CONST', 'FLOAT_CONST', 'STRING_CONST',
        
        # Operators
        'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MODULO',
        'EQ', 'NE', 'LT', 'GT', 'LE', 'GE',
        'AND', 'OR', 'NOT', 'ASSIGN',
        
        # Delimiters
        'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE',
        'SEMICOLON', 'COMMA', 'COLON'
    )
    
    # Reserved words
    reserved = {
        'program': 'PROGRAM',
        'var': 'VAR',
        'int': 'INTEGER',
        'float': 'FLOAT',
        'string': 'STRING',
        'boolean': 'BOOLEAN',
        'void': 'VOID',
        'if': 'IF',
        'else': 'ELSE',
        'while': 'WHILE',
        'for': 'FOR',
        'function': 'FUNCTION',
        'return': 'RETURN',
        'print': 'PRINT',
        'true': 'TRUE',
        'false': 'FALSE'
    }
    
    # Regular expression rules for simple tokens
    t_PLUS = r'\+'
    t_MINUS = r'-'
    t_TIMES = r'\*'
    t_DIVIDE = r'/'
    t_MODULO = r'%'
    t_EQ = r'=='
    t_NE = r'!='
    t_LT = r'<'
    t_GT = r'>'
    t_LE = r'<='
    t_GE = r'>='
    t_AND = r'&&'
    t_OR = r'\|\|'
    t_NOT = r'!'
    t_ASSIGN = r'='
    t_LPAREN = r'\('
    t_RPAREN = r'\)'
    t_LBRACE = r'\{'
    t_RBRACE = r'\}'
    t_SEMICOLON = r';'
    t_COMMA = r','
    t_COLON = r':'
    
    # Regular expression rules with action code
    def t_ID(self, t):
        r'[a-zA-Z_][a-zA-Z0-9_]*'
        t.type = self.reserved.get(t.value, 'ID')  # Check for reserved words
        return t
    
    def t_FLOAT_CONST(self, t):
        r'\d+\.\d+'
        try:
            t.value = float(t.value)
        except ValueError:
            self.error_handler.log_error(f"Line {t.lineno}: Float value too large {t.value}")
            t.value = 0.0
        return t
        
    def t_INTEGER_CONST(self, t):
        r'\d+'
        try:
            t.value = int(t.value)
        except ValueError:
            self.error_handler.log_error(f"Line {t.lineno}: Integer value too large {t.value}")
            t.value = 0
        return t
    
    def t_STRING_CONST(self, t):
        r'"[^"]*"'
        t.value = t.value[1:-1]  # Remove quotes
        return t
    
    # Define a rule so we can track line numbers
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)
    
    # A string containing ignored characters (spaces, tabs, and carriage returns)
    t_ignore = ' \t\r'
    
    # Comments
    def t_COMMENT(self, t):
        r'//.*'
        pass  # No return value. Token discarded
    
    # Error handling rule
    def t_error(self, t):
        self.error_handler.log_error(f"Line {t.lineno}: Illegal character '{t.value[0]}'")
        t.lexer.skip(1)
    
    # Build the lexer
    def __init__(self):
        self.error_handler = ErrorHandler()
        self.lexer = None
        
    def build(self, **kwargs):
        self.lexer = lex.lex(module=self, **kwargs)
    
    def input(self, data):
        self.lexer.input(data)
    
    def token(self):
        return self.lexer.token()
    
    def tokenize(self, data):
        """
        Tokenize the input string and return a list of tokens.
        """
        self.input(data)
        tokens = []
        while True:
            tok = self.token()
            if not tok:
                break
            tokens.append(tok)
        return tokens
