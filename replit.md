# Toy Language Compiler

## Overview

This is a Python-based compiler for a toy programming language that implements all standard compiler phases. The project demonstrates the complete compilation pipeline from lexical analysis to code generation, packaged with both a command-line interface and a Flask web application for interactive use.

## System Architecture

The compiler follows a traditional multi-phase architecture:

1. **Frontend**: Flask web application with Bootstrap UI
2. **Compiler Pipeline**: Modular compilation phases
3. **Output Generation**: Python code generation
4. **Error Handling**: Centralized error reporting system

## Key Components

### Web Interface
- **Flask Application** (`app.py`, `main.py`): Web server providing interactive compilation interface
- **Templates** (`templates/`): HTML pages for compiler interface, documentation, and examples
- **Static Assets** (`static/`): CSS styling for dark theme UI
- **Examples** (`examples/`): Sample toy language programs (hello_world, factorial, fibonacci, arithmetic, conditional)

### Compiler Modules (`compiler/`)
- **Lexer** (`lexer.py`): Tokenizes source code using PLY (Python Lex-Yacc)
- **Parser** (`parser.py`): Builds Abstract Syntax Tree from tokens using PLY yacc
- **AST** (`ast.py`): Abstract Syntax Tree node definitions
- **Semantic Analyzer** (`semantic_analyzer.py`): Type checking and symbol table management
- **Symbol Table** (`symbol_table.py`): Scoped symbol management for variables and functions
- **Intermediate Code Generator** (`intermediate_code.py`): Three-address code generation
- **Optimizer** (`optimizer.py`): Basic optimizations (constant folding, dead code elimination)
- **Code Generator** (`code_generator.py`): Python code output generation
- **Error Handler** (`error_handler.py`): Centralized error and warning management

### Command Line Interface
- **CLI Tool** (`toy_compiler.py`): Standalone compiler with various output options

## Data Flow

1. **Source Input**: Toy language source code (via web interface or file)
2. **Lexical Analysis**: Source → Tokens
3. **Syntax Analysis**: Tokens → AST
4. **Semantic Analysis**: AST → Type-checked AST + Symbol Table
5. **Intermediate Code**: AST → Three-address code
6. **Optimization**: Intermediate code → Optimized intermediate code
7. **Code Generation**: Optimized code → Python target code
8. **Output**: Generated Python code or compilation errors

## External Dependencies

- **PLY (Python Lex-Yacc)**: Lexer and parser generation
- **Flask**: Web framework for interactive interface
- **Bootstrap**: Frontend styling framework (CDN)
- **Python 3.11+**: Runtime environment

## Deployment Strategy

- **Platform**: Replit with Python 3.11 environment
- **Server**: Gunicorn WSGI server on port 5000
- **Scaling**: Autoscale deployment target
- **Development**: Hot reload with `--reload` flag

## Changelog

- June 24, 2025: Initial setup with complete compiler pipeline
- June 24, 2025: Finalized with 3 core example programs (hello_world, factorial, fibonacci)
- June 24, 2025: Fixed all syntax errors and semantic analysis issues
- June 24, 2025: All examples verified to pass through all compiler phases without errors
- June 24, 2025: Optimizer fixed to handle type checking properly
- June 24, 2025: Added 2 additional example programs (arithmetic, conditional) demonstrating various language features

## User Preferences

Preferred communication style: Simple, everyday language.