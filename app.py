import os
from flask import Flask, render_template, request, flash, session, jsonify

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic_analyzer import SemanticAnalyzer
from compiler.intermediate_code import IntermediateCodeGenerator
from compiler.optimizer import Optimizer
from compiler.code_generator import CodeGenerator
from compiler.error_handler import ErrorHandler

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compile', methods=['GET', 'POST'])
def compile_code():
    source_code = ""
    lexer_output = ""
    parser_output = ""
    semantic_output = ""
    intermediate_output = ""
    optimized_output = ""
    target_output = ""
    error_output = ""
    intermediate_code = None
    optimized_code = None
    
    # Create error handler
    error_handler = ErrorHandler()
    
    # Handle example code loading from GET parameter
    example = request.args.get('example')
    if example:
        try:
            with open(f'examples/{example}.toy', 'r') as f:
                source_code = f.read()
        except Exception as e:
            error_output = f"Error loading example: {str(e)}"
            error_handler.log_error(f"Error loading example: {str(e)}")
    
    if request.method == 'POST':
        source_code = request.form.get('source_code', '')
        
        # Lexical Analysis
        lexer = Lexer()
        lexer.build()
        lexer.input(source_code)
        tokens = []
        while True:
            token = lexer.token()
            if not token:
                break
            tokens.append(f"Token(type={token.type}, value={token.value}, line={token.lineno}, pos={token.lexpos})")
        lexer_output = "\n".join(tokens)
        
        # Syntax Analysis
        parser = Parser()
        parser.build()
        ast = None
        try:
            ast = parser.parse(source_code)
            parser_output = str(ast) if ast else "No AST generated"
            if not ast:
                error_handler.log_error(f"No AST was generated, check for syntax errors")
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            parser_output = f"Parser error: {str(e)}\n{error_details}"
            error_handler.log_error(f"Parser error: {str(e)}")
        
        # Semantic Analysis
        if ast:
            semantic_analyzer = SemanticAnalyzer()
            try:
                result = semantic_analyzer.analyze(ast)
                semantic_output = "Semantic analysis " + ("passed" if result else "failed")
            except Exception as e:
                semantic_output = f"Semantic analysis error: {str(e)}"
                error_handler.log_error(f"Semantic analysis error: {str(e)}")
        
        # Intermediate Code Generation
        if ast and not error_handler.has_errors():
            try:
                ic_generator = IntermediateCodeGenerator()
                intermediate_code = ic_generator.generate(ast)
                intermediate_output = str(intermediate_code)
            except Exception as e:
                intermediate_output = f"Intermediate code generation error: {str(e)}"
                error_handler.log_error(f"Intermediate code generation error: {str(e)}")
        
        # Optimization
        if intermediate_code and not error_handler.has_errors():
            try:
                optimizer = Optimizer(intermediate_code)
                optimized_code = optimizer.optimize()
                optimized_output = str(optimized_code)
            except Exception as e:
                optimized_output = f"Optimization error: {str(e)}"
                error_handler.log_error(f"Optimization error: {str(e)}")
        
        # Code Generation
        if optimized_code and not error_handler.has_errors():
            try:
                code_generator = CodeGenerator(optimized_code)
                target_code = code_generator.generate()
                target_output = target_code
            except Exception as e:
                target_output = f"Code generation error: {str(e)}"
                error_handler.log_error(f"Code generation error: {str(e)}")
        
        # Error Reporting
        error_output = error_handler.report()
    
    return render_template('compile.html', 
                           source_code=source_code,
                           lexer_output=lexer_output,
                           parser_output=parser_output,
                           semantic_output=semantic_output,
                           intermediate_output=intermediate_output,
                           optimized_output=optimized_output,
                           target_output=target_output,
                           error_output=error_output)

@app.route('/documentation')
def documentation():
    return render_template('documentation.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
