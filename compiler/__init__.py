# This file makes the compiler directory a package
from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic_analyzer import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import Optimizer
from compiler.code_generator import CodeGenerator
from compiler.error_handler import ErrorHandler

__all__ = [
    'Lexer',
    'Parser',
    'SemanticAnalyzer',
    'IntermediateCodeGenerator',
    'Optimizer',
    'CodeGenerator',
    'ErrorHandler'
]
