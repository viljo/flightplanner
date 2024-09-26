import ply.lex as lex
from .tokens import tokens

# Regular expression rules for simple tokens
t_LBRACE = r"\{"
t_RBRACE = r"\}"
t_EQUALS = r"="
t_IDENTIFIER = r"[A-Z][a-zA-Z0-9]+"
t_PROPERTY= r"(\.)|([a-z][a-zA-z]+)"

# No return value. Token discarded
def t_COMMENT(t):
    r'\#.*'
    pass
    
# Regular expression rule for string literals
def t_STRING(t):
    r"\"([^\\\n]|(\\.))*?\" "
    t.value = t.value.strip('"')  # Remove the surrounding quotes
    return t

# A regular expression rule with some action code
def t_NUMBER(t):
    r"(-)?(\d+(\.\d+)?)|([XYZ])"
    if t.value in "XYZ":
        return t
    t.value = float(t.value) if "." in t.value else int(t.value)
    return t


# Define a rule so we can track line numbers
def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


# A string containing ignored characters (spaces, tabs, left and right brace)
t_ignore = " \t,[]"


# Error handling rule
def t_error(t):
    print(f"Illegal character '{t.value[0]}' at '{t.lexer.lineno}:{str(t.lexer)}'")
    raise ValueError(f"Unknown character {t.value[0]} at {t.lexer.lineno}:{str(t.lexer)}")


lexer = lex.lex()
