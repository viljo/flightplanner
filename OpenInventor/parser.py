import ply.yacc as yacc
from .tokens import tokens

# This file contains all explicity rules for the syntax.
# The output from the parser is a {} contaning all objects found.
# An object is a Node, which contains a list of Nodes and properties
# A property is a named member with an associated value.
# How nodes are parsed can be seen in p_node.
# Rules may be referenced by name from withing other rules.

#for example:
# Node has a the fields 'type', 'kind' and 'children', where children is
# a list of properties and nodes.
# Properties have the fields 'type', 'kind' and 'value'
# 

# The syntax does NOT support dynamic fields, such as GlobalFields, object bindings
# or realTime properties.

def p_scene(p):
    """scene : node"""
    p[0] = p[1]

def p_node_or_property(p):
    """data : node
    | string_assignment
    | PROPERTY value_list"""
    if p[1] == "realTime":
        p[0] = {'type':'property', "kind":"realTime", "value":True}
    elif p[1] == "string":
        p[0] = {'type':'property', "kind":p[1], "value":p[2]}
    elif len(p) == 3:
        p[0] = {'type':'property', 'kind':p[1], "value":p[2], "children":[]}
    else:
        p[0] = {'type':"node", "kind":p[1]["kind"], 'children':p[1]["children"]}

def p_data_list(p):
    """data_list : data_list data
    | data"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]

def p_value_list(p):
    """value_list : value_list NUMBER
    | value_list STRING
    | STRING
    | NUMBER"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]


def p_node(p):
    """node : IDENTIFIER LBRACE data_list RBRACE
    | IDENTIFIER LBRACE RBRACE"""
    if len(p) == 5:
        p[0] = {"type":"node", "kind":p[1], "children":p[3]}
    else:
        p[0] = {"type":"node", "kind":p[1], "children":[]}


def p_string_assignment(p):
    """string_assignment : PROPERTY STRING EQUALS node
    | PROPERTY EQUALS node"""
    if len(p) == 5:
        p[0] = {"type": "property", "kind":p[1], "value":p[2], "children":p[4]}
    else:
        p[0] = {"type": "property", "kind":p[1], "value":"", "children":p[3]}


def p_error(p):
    print(f"Syntax error at '{p.value}' at line {p.lineno}")
    raise ValueError("Invalid syntax")


parser = yacc.yacc()
