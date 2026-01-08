class Symbol:
    """
    Symbol class representing entries in the symbol table.
    """
    def __init__(self, name, type_, kind, param_types=None):
        self.name = name  # Symbol name
        self.type_ = type_  # Type (int, float, boolean, string, etc.)
        self.kind = kind  # Variable, function, etc.
        self.param_types = param_types or []  # Parameter types for functions
    
    def __str__(self):
        if self.kind == 'function':
            return f"Symbol(name={self.name}, type={self.type_}, kind={self.kind}, params={self.param_types})"
        return f"Symbol(name={self.name}, type={self.type_}, kind={self.kind})"


class SymbolTable:
    """
    Symbol table for managing variable and function declarations.
    Supports nested scopes.
    """
    def __init__(self):
        self.scopes = [{}]  # Start with global scope
    
    def enter_scope(self):
        """
        Enter a new scope.
        """
        self.scopes.append({})
    
    def exit_scope(self):
        """
        Exit the current scope.
        """
        if len(self.scopes) > 1:
            self.scopes.pop()
    
    def insert(self, name, symbol):
        """
        Insert a symbol into the current scope.
        """
        self.scopes[-1][name] = symbol
    
    def lookup(self, name):
        """
        Look up a symbol in all scopes, from innermost to outermost.
        Returns None if the symbol is not found.
        """
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None
    
    def lookup_in_current_scope(self, name):
        """
        Look up a symbol in the current scope only.
        Returns None if the symbol is not found.
        """
        return self.scopes[-1].get(name)
    
    def __str__(self):
        """
        String representation of the symbol table.
        """
        result = "Symbol Table:\n"
        for i, scope in enumerate(self.scopes):
            result += f"Scope {i}:\n"
            for name, symbol in scope.items():
                result += f"  {symbol}\n"
        return result
