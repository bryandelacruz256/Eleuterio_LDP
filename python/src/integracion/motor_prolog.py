import re
from datetime import datetime

class Term:
    def __init__(self, functor, args):
        self.functor = functor
        self.args = args

    def __repr__(self):
        if self.functor in ('=:=', '=\\=', '=<', '>=', '>', '<', '='):
            return f"({self.args[0]} {self.functor} {self.args[1]})"
        return f"{self.functor}({', '.join(map(repr, self.args))})"

class Var:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.name

class Rule:
    def __init__(self, head, body):
        self.head = head
        self.body = body

    def __repr__(self):
        if not self.body:
            return f"{self.head}."
        return f"{self.head} :- {', '.join(map(repr, self.body))}."

# Tokenizador para sintaxis Prolog
def tokenize(s):
    token_spec = [
        ('STRING', r"'[^']*'"),
        ('NUMBER', r'\d+(?:\.\d+)?'),
        ('OPERATOR', r'=:=|=\\=|=<|>=|:-|>|<|='),
        ('WORD', r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('PUNCT', r'[(),\.]'),
        ('SKIP', r'[ \t\n\r]+'),
        ('COMMENT', r'%.*')
    ]
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_spec)
    tokens = []
    for mo in re.finditer(tok_regex, s):
        kind = mo.lastgroup
        value = mo.group(kind)
        if kind == 'SKIP' or kind == 'COMMENT':
            continue
        elif kind == 'STRING':
            value = value[1:-1]  # Quitar comillas simples
        tokens.append((kind, value))
    return tokens

# Parser recursivo para términos y cláusulas
class PrologParser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_val=None):
        tok = self.peek()
        if not tok:
            raise SyntaxError("Fin de entrada inesperado")
        if expected_val and tok[1] != expected_val:
            raise SyntaxError(f"Se esperaba '{expected_val}', pero se obtuvo '{tok[1]}'")
        self.pos += 1
        return tok

    def parse_term(self):
        left = self.parse_primary_term()
        next_tok = self.peek()
        if next_tok and next_tok[0] == 'OPERATOR' and next_tok[1] in ('=:=', '=\\=', '=<', '>=', '>', '<', '='):
            op = self.consume()[1]
            right = self.parse_term()
            return Term(op, [left, right])
        return left

    def parse_primary_term(self):
        tok = self.peek()
        if not tok:
            raise SyntaxError("Término vacío")
        
        if tok[0] == 'NUMBER':
            self.consume()
            return float(tok[1]) if '.' in tok[1] else int(tok[1])
        elif tok[0] == 'STRING':
            self.consume()
            return tok[1]
        elif tok[0] == 'WORD':
            name = tok[1]
            self.consume()
            next_tok = self.peek()
            if next_tok and next_tok[1] == '(':
                self.consume('(')
                args = []
                while True:
                    args.append(self.parse_term())
                    if self.peek() and self.peek()[1] == ',':
                        self.consume(',')
                    else:
                        break
                self.consume(')')
                return Term(name, args)
            else:
                if name[0].isupper() or name[0] == '_':
                    return Var(name)
                else:
                    return name  # Atomo constante
        else:
            raise SyntaxError(f"Token inesperado: {tok}")

    def parse_clause(self):
        head = self.parse_term()
        next_tok = self.peek()
        if next_tok and next_tok[1] == ':-':
            self.consume(':-')
            body = []
            while True:
                body.append(self.parse_term())
                if self.peek() and self.peek()[1] == ',':
                    self.consume(',')
                else:
                    break
            self.consume('.')
            return Rule(head, body)
        else:
            self.consume('.')
            return Rule(head, [])

# Clases de unificación y resolución
def resolve(val, bindings):
    while isinstance(val, Var) and val.name in bindings:
        val = bindings[val.name]
    return val

def resolve_term(t, bindings):
    if isinstance(t, Term):
        return Term(t.functor, [resolve_term(a, bindings) for a in t.args])
    else:
        return resolve(t, bindings)

def eval_expr(val, bindings):
    val = resolve(val, bindings)
    if isinstance(val, (int, float, str)):
        return val
    return None

def unify(x, y, bindings):
    x = resolve(x, bindings)
    y = resolve(y, bindings)

    if isinstance(x, Var):
        if x.name == '_':
            return True
        if not (isinstance(y, Var) and y.name == x.name):
            bindings[x.name] = y
        return True

    if isinstance(y, Var):
        if y.name == '_':
            return True
        bindings[y.name] = x
        return True

    if isinstance(x, Term) and isinstance(y, Term):
        if x.functor != y.functor or len(x.args) != len(y.args):
            return False
        for ax, ay in zip(x.args, y.args):
            if not unify(ax, ay, bindings):
                return False
        return True

    return x == y

class VariableRenamer:
    def __init__(self, count):
        self.count = count
        self.var_map = {}

    def rename(self, x):
        if isinstance(x, Var):
            if x.name == '_':
                return x
            if x.name not in self.var_map:
                self.var_map[x.name] = Var(f"{x.name}_{self.count}")
            return self.var_map[x.name]
        elif isinstance(x, Term):
            return Term(x.functor, [self.rename(a) for a in x.args])
        else:
            return x

def rename_variables(rule, count):
    renamer = VariableRenamer(count)
    new_head = renamer.rename(rule.head)
    new_body = [renamer.rename(b) for b in rule.body]
    return Rule(new_head, new_body)

# Motor de Inferencia Prolog
class PrologEngine:
    def __init__(self):
        self.rules = []

    def consult_file(self, filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Limpiar comentarios y procesar líneas vacías
        lines = []
        for line in content.split('\n'):
            line = re.sub(r'%.*', '', line).strip()
            if line:
                lines.append(line)

        # Unir enunciados que terminen en punto
        statement = ""
        for line in lines:
            statement += " " + line
            if statement.strip().endswith('.'):
                self.add_rule(statement.strip())
                statement = ""

    def add_rule(self, rule_str):
        tokens = tokenize(rule_str)
        if not tokens:
            return
        parser = PrologParser(tokens)
        rule = parser.parse_clause()
        self.rules.append(rule)

    def query(self, query_str):
        tokens = tokenize(query_str)
        if not tokens:
            return []
        parser = PrologParser(tokens)
        query_term = parser.parse_term()
        if self.pos_dot_needed(query_str):
            # Consumir el punto final si existe
            if parser.peek() and parser.peek()[1] == '.':
                parser.consume('.')

        solutions = []
        for bindings in self._solve([query_term], {}, 0):
            # Filtrar solo las variables de la consulta original para retornar
            original_vars = self._get_vars(query_term)
            result = {}
            for v in original_vars:
                resolved_val = resolve(Var(v), bindings)
                # Si el resultado es un objeto Term o Var, representarlo como string
                if isinstance(resolved_val, (Term, Var)):
                    result[v] = str(resolved_val)
                else:
                    result[v] = resolved_val
            solutions.append(result)
        return solutions

    def pos_dot_needed(self, s):
        return s.strip().endswith('.')

    def _get_vars(self, term):
        vars_found = set()
        def collect(x):
            if isinstance(x, Var):
                if x.name != '_':
                    vars_found.add(x.name)
            elif isinstance(x, Term):
                for a in x.args:
                    collect(a)
        collect(term)
        return vars_found

    def _solve(self, goals, bindings, counter):
        if not goals:
            yield bindings
            return

        first, rest = goals[0], goals[1:]
        first = resolve_term(first, bindings)

        # Evaluador de Comparaciones y Operaciones Aritméticas
        if isinstance(first, Term) and first.functor in ('=:=', '=\\=', '=<', '>=', '>', '<', '='):
            op = first.functor
            left = resolve(first.args[0], bindings)
            right = resolve(first.args[1], bindings)
            
            if op == '=':
                new_bindings = bindings.copy()
                if unify(left, right, new_bindings):
                    yield from self._solve(rest, new_bindings, counter)
                return

            left_val = eval_expr(left, bindings)
            right_val = eval_expr(right, bindings)

            if left_val is None or right_val is None:
                return

            is_true = False
            try:
                if op == '=:=': is_true = (float(left_val) == float(right_val))
                elif op == '=\\=': is_true = (float(left_val) != float(right_val))
                elif op == '=<': is_true = (float(left_val) <= float(right_val))
                elif op == '>=': is_true = (float(left_val) >= float(right_val))
                elif op == '>': is_true = (float(left_val) > float(right_val))
                elif op == '<': is_true = (float(left_val) < float(right_val))
            except ValueError:
                # Si no son numéricos, comparar como strings
                if op == '=:=': is_true = (left_val == right_val)
                elif op == '=\\=': is_true = (left_val != right_val)

            if is_true:
                yield from self._solve(rest, bindings, counter)
            return

        # Predicado especial: dias_restantes(FechaVenc, FechaHoy, ResultadoDias)
        elif isinstance(first, Term) and first.functor == 'dias_restantes':
            venc = eval_expr(resolve(first.args[0], bindings), bindings)
            hoy = eval_expr(resolve(first.args[1], bindings), bindings)
            d_arg = first.args[2]

            if isinstance(venc, str) and isinstance(hoy, str):
                try:
                    d1 = datetime.strptime(venc, "%Y-%m-%d")
                    d2 = datetime.strptime(hoy, "%Y-%m-%d")
                    diff_days = (d1 - d2).days
                    new_bindings = bindings.copy()
                    if unify(diff_days, d_arg, new_bindings):
                        yield from self._solve(rest, new_bindings, counter)
                except Exception:
                    pass
            return

        # Resolución estándar de Prolog con Backtracking
        for rule in self.rules:
            renamed_rule = rename_variables(rule, counter)
            new_bindings = bindings.copy()
            if unify(first, renamed_rule.head, new_bindings):
                new_goals = renamed_rule.body + rest
                yield from self._solve(new_goals, new_bindings, counter + 1)
