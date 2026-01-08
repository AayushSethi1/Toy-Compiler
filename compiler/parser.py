import ply.yacc as yacc
from compiler.lexer import Lexer
from compiler.ast import (
    Program, Block, VarDeclaration, Type, BinaryOp, UnaryOp,
    IfStatement, WhileStatement, ForStatement, FunctionDeclaration,
    FunctionCall, ReturnStatement, PrintStatement, Assignment,
    Variable, Constant
)
from compiler.error_handler import ErrorHandler

class Parser:
    """
    Syntax analyzer for the toy language.
    Implements grammar rules and creates an Abstract Syntax Tree (AST).
    """
    
    def __init__(self):
        self.lexer = Lexer()
        self.lexer.build()
        self.tokens = self.lexer.tokens
        self.error_handler = ErrorHandler()
        self.parser = None
        
        # Connect to the lexer's error handler
        self.lexer.error_handler = self.error_handler
        
    def build(self, **kwargs):
        self.parser = yacc.yacc(module=self, **kwargs)
    
    def parse(self, data):
        return self.parser.parse(data, lexer=self.lexer.lexer)
    
    # Grammar rules
    def p_program(self, p):
        '''program : PROGRAM ID LBRACE block RBRACE'''
        p[0] = Program(p[2], p[4])
    
    def p_block(self, p):
        '''block : statement_list'''
        p[0] = Block(p[1])
    
    def p_statement_list(self, p):
        '''statement_list : statement
                          | statement statement_list'''
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [p[1]] + p[2]
    
    def p_statement(self, p):
        '''statement : var_declaration
                     | assignment
                     | if_statement
                     | while_statement
                     | for_statement
                     | function_declaration
                     | function_call SEMICOLON
                     | return_statement
                     | print_statement'''
        p[0] = p[1]
    
    def p_var_declaration(self, p):
        '''var_declaration : VAR ID COLON type SEMICOLON
                           | VAR ID COLON type ASSIGN expression SEMICOLON'''
        if len(p) == 6:
            p[0] = VarDeclaration(p[2], p[4], None)
        else:
            p[0] = VarDeclaration(p[2], p[4], p[6])
    
    def p_type(self, p):
        '''type : INTEGER
                | FLOAT
                | STRING
                | BOOLEAN
                | VOID'''
        p[0] = Type(p[1])
    
    def p_assignment(self, p):
        '''assignment : ID ASSIGN expression SEMICOLON'''
        p[0] = Assignment(p[1], p[3])
    
    def p_expression(self, p):
        '''expression : logical_expression'''
        p[0] = p[1]
    
    def p_logical_expression(self, p):
        '''logical_expression : comparison_expression
                              | logical_expression AND comparison_expression
                              | logical_expression OR comparison_expression'''
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = BinaryOp(p[2], p[1], p[3])
    
    def p_comparison_expression(self, p):
        '''comparison_expression : arithmetic_expression
                                 | comparison_expression EQ arithmetic_expression
                                 | comparison_expression NE arithmetic_expression
                                 | comparison_expression LT arithmetic_expression
                                 | comparison_expression GT arithmetic_expression
                                 | comparison_expression LE arithmetic_expression
                                 | comparison_expression GE arithmetic_expression'''
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = BinaryOp(p[2], p[1], p[3])
    
    def p_arithmetic_expression(self, p):
        '''arithmetic_expression : term
                                 | arithmetic_expression PLUS term
                                 | arithmetic_expression MINUS term'''
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = BinaryOp(p[2], p[1], p[3])
    
    def p_term(self, p):
        '''term : factor
                | term TIMES factor
                | term DIVIDE factor
                | term MODULO factor'''
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = BinaryOp(p[2], p[1], p[3])
    
    def p_factor(self, p):
        '''factor : primary
                  | PLUS factor
                  | MINUS factor
                  | NOT factor'''
        if len(p) == 2:
            p[0] = p[1]
        else:
            p[0] = UnaryOp(p[1], p[2])
    
    def p_primary(self, p):
        '''primary : ID
                   | INTEGER_CONST
                   | FLOAT_CONST
                   | STRING_CONST
                   | TRUE
                   | FALSE
                   | LPAREN expression RPAREN
                   | function_call'''
        if len(p) == 2:
            if p.slice[1].type == 'ID':
                p[0] = Variable(p[1])
            elif p.slice[1].type == 'INTEGER_CONST':
                p[0] = Constant(p[1], 'int')
            elif p.slice[1].type == 'FLOAT_CONST':
                p[0] = Constant(p[1], 'float')
            elif p.slice[1].type == 'STRING_CONST':
                p[0] = Constant(p[1], 'string')
            elif p.slice[1].type == 'TRUE':
                p[0] = Constant(True, 'boolean')
            elif p.slice[1].type == 'FALSE':
                p[0] = Constant(False, 'boolean')
            else:
                # This should never happen, but just in case
                p[0] = Constant(p[1], 'string')
        else:
            p[0] = p[2]
    
    def p_if_statement(self, p):
        '''if_statement : IF LPAREN expression RPAREN LBRACE block RBRACE
                        | IF LPAREN expression RPAREN LBRACE block RBRACE ELSE LBRACE block RBRACE'''
        if len(p) == 8:
            p[0] = IfStatement(p[3], p[6], None)
        else:
            p[0] = IfStatement(p[3], p[6], p[10])
    
    def p_while_statement(self, p):
        '''while_statement : WHILE LPAREN expression RPAREN LBRACE block RBRACE'''
        p[0] = WhileStatement(p[3], p[6])
    
    def p_for_statement(self, p):
        '''for_statement : FOR LPAREN var_declaration expression SEMICOLON assignment RPAREN LBRACE block RBRACE'''
        p[0] = ForStatement(p[3], p[4], p[6], p[9])
    
    def p_function_declaration(self, p):
        '''function_declaration : FUNCTION ID LPAREN parameter_list RPAREN COLON type LBRACE block RBRACE
                                | FUNCTION ID LPAREN RPAREN COLON type LBRACE block RBRACE'''
        if len(p) == 11:
            p[0] = FunctionDeclaration(p[2], p[4], p[7], p[9])
        else:
            p[0] = FunctionDeclaration(p[2], [], p[6], p[8])
    
    def p_parameter_list(self, p):
        '''parameter_list : parameter
                          | parameter COMMA parameter_list'''
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [p[1]] + p[3]
    
    def p_parameter(self, p):
        '''parameter : ID COLON type'''
        p[0] = VarDeclaration(p[1], p[3], None)
    
    def p_function_call(self, p):
        '''function_call : ID LPAREN argument_list RPAREN
                         | ID LPAREN RPAREN'''
        if len(p) == 5:
            p[0] = FunctionCall(p[1], p[3])
        else:
            p[0] = FunctionCall(p[1], [])
    
    def p_argument_list(self, p):
        '''argument_list : expression
                         | expression COMMA argument_list'''
        if len(p) == 2:
            p[0] = [p[1]]
        else:
            p[0] = [p[1]] + p[3]
    
    def p_return_statement(self, p):
        '''return_statement : RETURN expression SEMICOLON
                            | RETURN SEMICOLON'''
        if len(p) == 4:
            p[0] = ReturnStatement(p[2])
        else:
            p[0] = ReturnStatement(None)
    
    def p_print_statement(self, p):
        '''print_statement : PRINT LPAREN expression RPAREN SEMICOLON'''
        p[0] = PrintStatement(p[3])
    
    # Error rule for syntax errors
    def p_error(self, p):
        if p:
            self.error_handler.log_error(f"Syntax error at '{p.value}', line {p.lineno}")
        else:
            self.error_handler.log_error("Syntax error at EOF")
