import ply.yacc as yacc
import sys
import os

# Ensure the correct path to import lexer and ast_nodes
from lexer import tokens
from ast_nodes import *

# Precedence rules for math operations
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

def p_program(p):
    '''program : statement_list'''
    p[0] = Program(p[1])

def p_statement_list(p):
    '''statement_list : statement
                      | statement_list statement'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[2]]

def p_statement(p):
    '''statement : decl_stmt
                 | assign_stmt
                 | if_stmt
                 | while_stmt
                 | print_stmt'''
    p[0] = p[1]

def p_type_specifier(p):
    '''type_specifier : TYPE_INT
                      | TYPE_FLOAT'''
    p[0] = p[1]

def p_decl_stmt(p):
    '''decl_stmt : type_specifier ID SEMI
                 | type_specifier ID ASSIGN expression SEMI'''
    if len(p) == 4:
        p[0] = VarDecl(p[1], Identifier(p[2], p.lineno(2)), p.lineno(1))
    else:
        p[0] = VarDeclAssign(p[1], Identifier(p[2], p.lineno(2)), p[4], p.lineno(1))

def p_assign_stmt(p):
    '''assign_stmt : ID ASSIGN expression SEMI'''
    p[0] = AssignStmt(Identifier(p[1], p.lineno(1)), p[3], p.lineno(1))

def p_if_stmt(p):
    '''if_stmt : IF LPAREN condition RPAREN block
               | IF LPAREN condition RPAREN block ELSE block'''
    if len(p) == 6:
        p[0] = IfStmt(p[3], p[5], None, p.lineno(1))
    else:
        p[0] = IfStmt(p[3], p[5], p[7], p.lineno(1))

def p_while_stmt(p):
    '''while_stmt : WHILE LPAREN condition RPAREN block'''
    p[0] = WhileStmt(p[3], p[5], p.lineno(1))

def p_print_stmt(p):
    '''print_stmt : PRINT LPAREN expression RPAREN SEMI'''
    p[0] = PrintStmt(p[3], p.lineno(1))

def p_block(p):
    '''block : LBRACE statement_list RBRACE
             | LBRACE RBRACE'''
    if len(p) == 4:
        p[0] = p[2]
    else:
        p[0] = []

def p_condition(p):
    '''condition : expression EQ expression
                 | expression NEQ expression
                 | expression LT expression
                 | expression GT expression
                 | expression LE expression
                 | expression GE expression'''
    p[0] = RelOp(p[1], p[2], p[3], p.lineno(2))

def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression'''
    p[0] = BinOp(p[1], p[2], p[3], p.lineno(2))

def p_expression_group(p):
    '''expression : LPAREN expression RPAREN'''
    p[0] = p[2]

def p_expression_number(p):
    '''expression : NUMBER'''
    p[0] = Number(p[1], 'int', p.lineno(1))

def p_expression_float(p):
    '''expression : FLOAT_NUMBER'''
    p[0] = Number(p[1], 'float', p.lineno(1))

def p_expression_id(p):
    '''expression : ID'''
    p[0] = Identifier(p[1], p.lineno(1))

def p_error(p):
    if p:
        print(f"Syntax error at token '{p.type}' (value: '{p.value}') on line {p.lineno}")
    else:
        print("Syntax error at EOF")

# Build the parser
parser = yacc.yacc()

def parse_code(code):
    return parser.parse(code)
