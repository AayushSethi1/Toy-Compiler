#!/usr/bin/env python3
import sys
import argparse

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic_analyzer import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import Optimizer
from compiler.code_generator import CodeGenerator
from compiler.error_handler import ErrorHandler

def main():
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Toy Language Compiler')
    parser.add_argument('input_file', help='Source code file')
    parser.add_argument('-o', '--output', help='Output file (default: output.py)')
    parser.add_argument('-l', '--lex-only', action='store_true', help='Only perform lexical analysis')
    parser.add_argument('-p', '--parse-only', action='store_true', help='Only perform parsing')
    parser.add_argument('-s', '--semantic-only', action='store_true', help='Only perform semantic analysis')
    parser.add_argument('-i', '--intermediate', action='store_true', help='Output intermediate code')
    parser.add_argument('--no-optimize', action='store_true', help='Disable optimizations')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    args = parser.parse_args()
    
    # Set output file
    output_file = args.output if args.output else 'output.py'
    
    # Create error handler
    error_handler = ErrorHandler()
    
    # Read input file
    try:
        with open(args.input_file, 'r') as f:
            source_code = f.read()
    except Exception as e:
        print(f"Error reading input file: {e}")
        return 1
    
    # Lexical Analysis
    if args.verbose:
        print("Performing lexical analysis...")
    
    lexer = Lexer()
    lexer.build()
    lexer.input(source_code)
    
    if args.lex_only:
        print("Tokens:")
        while True:
            token = lexer.token()
            if not token:
                break
            print(f"Token(type={token.type}, value={token.value}, line={token.lineno}, pos={token.lexpos})")
        return 0
    
    # Syntax Analysis
    if args.verbose:
        print("Performing syntax analysis...")
    
    parser = Parser()
    parser.build()
    try:
        ast = parser.parse(source_code)
        if not ast:
            print("Error: No AST generated")
            return 1
    except Exception as e:
        print(f"Parser error: {e}")
        return 1
    
    if args.parse_only:
        print("Abstract Syntax Tree:")
        print(ast)
        return 0
    
    # Semantic Analysis
    if args.verbose:
        print("Performing semantic analysis...")
    
    semantic_analyzer = SemanticAnalyzer()
    try:
        result = semantic_analyzer.analyze(ast)
        if not result:
            print("Semantic analysis failed. See errors above.")
            return 1
    except Exception as e:
        print(f"Semantic analysis error: {e}")
        return 1
    
    if args.semantic_only:
        print("Semantic analysis passed.")
        return 0
    
    # Intermediate Code Generation
    if args.verbose:
        print("Generating intermediate code...")
    
    try:
        ic_generator = IntermediateCodeGenerator()
        intermediate_code = ic_generator.generate(ast)
    except Exception as e:
        print(f"Intermediate code generation error: {e}")
        return 1
    
    if args.intermediate:
        print("Intermediate Code:")
        print(intermediate_code)
    
    if args.no_optimize:
        optimized_code = intermediate_code
    else:
        # Optimization
        if args.verbose:
            print("Optimizing code...")
        
        try:
            optimizer = Optimizer(intermediate_code)
            optimized_code = optimizer.optimize()
        except Exception as e:
            print(f"Optimization error: {e}")
            return 1
        
        if args.intermediate:
            print("Optimized Intermediate Code:")
            print(optimized_code)
    
    # Code Generation
    if args.verbose:
        print("Generating target code...")
    
    try:
        code_generator = CodeGenerator(optimized_code)
        target_code = code_generator.generate()
    except Exception as e:
        print(f"Code generation error: {e}")
        return 1
    
    # Write output file
    try:
        with open(output_file, 'w') as f:
            f.write(target_code)
    except Exception as e:
        print(f"Error writing output file: {e}")
        return 1
    
    if args.verbose:
        print(f"Compilation successful. Output written to {output_file}")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
