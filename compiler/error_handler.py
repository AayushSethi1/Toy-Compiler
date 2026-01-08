class ErrorHandler:
    """
    Error handler for the compiler.
    Tracks and reports errors during compilation.
    """
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def log_error(self, message):
        """
        Log an error message.
        """
        self.errors.append(message)
        print(f"Error: {message}")
    
    def log_warning(self, message):
        """
        Log a warning message.
        """
        self.warnings.append(message)
        print(f"Warning: {message}")
    
    def has_errors(self):
        """
        Check if there are any errors.
        """
        return len(self.errors) > 0
    
    def has_warnings(self):
        """
        Check if there are any warnings.
        """
        return len(self.warnings) > 0
    
    def get_errors(self):
        """
        Get all error messages.
        """
        return self.errors
    
    def get_warnings(self):
        """
        Get all warning messages.
        """
        return self.warnings
    
    def get_error_count(self):
        """
        Get the number of errors.
        """
        return len(self.errors)
    
    def get_warning_count(self):
        """
        Get the number of warnings.
        """
        return len(self.warnings)
    
    def clear(self):
        """
        Clear all errors and warnings.
        """
        self.errors = []
        self.warnings = []
    
    def report(self):
        """
        Generate a report of all errors and warnings.
        """
        report = []
        
        if self.has_errors():
            report.append(f"Found {self.get_error_count()} errors:")
            for i, error in enumerate(self.errors):
                report.append(f"  {i+1}. {error}")
        
        if self.has_warnings():
            report.append(f"Found {self.get_warning_count()} warnings:")
            for i, warning in enumerate(self.warnings):
                report.append(f"  {i+1}. {warning}")
        
        if not self.has_errors() and not self.has_warnings():
            report.append("No errors or warnings found.")
        
        return "\n".join(report)
