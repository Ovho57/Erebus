"""Safe, focused symbolic mathematics engine for EREBUS.

This first engine milestone supports arithmetic expressions, symbolic
simplification, expansion, factorisation, equations, differentiation and
integration. It deliberately rejects unknown syntax instead of executing it.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from typing import Any

import sympy as sp


class MathInputError(ValueError):
    """Raised when a question is empty, unsupported, or mathematically invalid."""


@dataclass
class MathResult:
    topic: str
    answer: str
    steps: list[str]
    verified: bool
    exact: bool = True

    def as_dict(self) -> dict[str, Any]:
        return {
            "ok": True,
            "topic": self.topic,
            "answer": self.answer,
            "steps": self.steps,
            "verified": self.verified,
            "exact": self.exact,
        }


_FUNCTIONS = {
    "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "log": sp.log, "ln": sp.log, "exp": sp.exp, "abs": sp.Abs,
}
_CONSTANTS = {"pi": sp.pi, "e": sp.E}


class _SafeExpression(ast.NodeVisitor):
    """Convert a restricted Python expression AST into a SymPy expression."""

    def visit_Expression(self, node: ast.Expression):
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise MathInputError("Only numeric constants are allowed.")
        return sp.Integer(node.value) if isinstance(node.value, int) else sp.Float(node.value)

    def visit_Name(self, node: ast.Name):
        if node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        if node.id in _FUNCTIONS:
            return _FUNCTIONS[node.id]
        if not re.fullmatch(r"[a-zA-Z]", node.id):
            raise MathInputError(f"Unsupported symbol: {node.id}")
        return sp.Symbol(node.id)

    def visit_BinOp(self, node: ast.BinOp):
        left, right = self.visit(node.left), self.visit(node.right)
        operations = {
            ast.Add: lambda: left + right,
            ast.Sub: lambda: left - right,
            ast.Mult: lambda: left * right,
            ast.Div: lambda: left / right,
            ast.Pow: lambda: left ** right,
            ast.Mod: lambda: sp.Mod(left, right),
        }
        operation = operations.get(type(node.op))
        if operation is None:
            raise MathInputError("That operator is not supported.")
        return operation()

    def visit_UnaryOp(self, node: ast.UnaryOp):
        value = self.visit(node.operand)
        if isinstance(node.op, ast.UAdd):
            return value
        if isinstance(node.op, ast.USub):
            return -value
        raise MathInputError("That unary operator is not supported.")

    def visit_Call(self, node: ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
            raise MathInputError("That mathematical function is not supported.")
        if node.keywords:
            raise MathInputError("Named function arguments are not supported.")
        function = _FUNCTIONS[node.func.id]
        args = [self.visit(arg) for arg in node.args]
        if len(args) != 1:
            raise MathInputError("Use one input for this function.")
        return function(args[0])

    def generic_visit(self, node: ast.AST):
        raise MathInputError("The question contains unsupported syntax.")


def _clean_expression(text: str) -> str:
    value = text.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    value = value.replace("−", "-")
    # Common school notation: 3x, 2(x+1), and (x+1)(x-1).
    value = re.sub(r"(\d)([a-zA-Z])", r"\1*\2", value)
    value = re.sub(r"(\d|[a-zA-Z])\(", r"\1*(", value)
    value = re.sub(r"\)(\(", r")*(", value)
    value = re.sub(r"\)([a-zA-Z])", r")*\1", value)
    return value


def parse_expression(text: str) -> sp.Expr:
    cleaned = _clean_expression(text)
    if not cleaned or len(cleaned) > 300:
        raise MathInputError("Enter a mathematical expression under 300 characters.")
    try:
        tree = ast.parse(cleaned, mode="eval")
        result = _SafeExpression().visit(tree)
        if not isinstance(result, sp.Basic):
            raise MathInputError("That expression could not be interpreted.")
        return result
    except MathInputError:
        raise
    except (SyntaxError, TypeError, ValueError, ZeroDivisionError) as exc:
        raise MathInputError("I couldn't understand that expression. Check the symbols and brackets.") from exc


def _format(value: Any) -> str:
    return sp.sstr(value)


def _symbols(expression: sp.Expr) -> list[sp.Symbol]:
    return sorted(expression.free_symbols, key=lambda symbol: symbol.name)


def solve_question(question: str) -> dict[str, Any]:
    """Interpret and solve one supported maths request."""
    if not isinstance(question, str) or not question.strip():
        raise MathInputError("Enter a maths question first.")
    if len(question) > 500:
        raise MathInputError("Please keep the question under 500 characters.")

    original = question.strip()
    lowered = original.lower()
    text = re.sub(
        r"^(please\s+)?(calculate|compute|evaluate|work out|simplify|expand|factorise|factorize|differentiate|derive|integrate|solve)\s+",
        "", original, flags=re.I,
    ).strip().rstrip("?")
    variable = sp.Symbol("x")

    if lowered.startswith(("differentiate ", "derive ")):
        pieces = re.split(r"\s+with respect to\s+", text, maxsplit=1, flags=re.I)
        expr = parse_expression(pieces[0])
        symbol = sp.Symbol(pieces[1].strip()) if len(pieces) == 2 else ( _symbols(expr)[0] if _symbols(expr) else variable )
        answer = sp.diff(expr, symbol)
        return MathResult("Differentiation", _format(answer),
            [f"Start with f({symbol}) = {_format(expr)}.", f"Differentiate each term with respect to {symbol}.", f"Result: {_format(answer)}."],
            sp.simplify(answer - sp.diff(expr, symbol)) == 0).as_dict()

    if lowered.startswith("integrate "):
        pieces = re.split(r"\s+with respect to\s+", text, maxsplit=1, flags=re.I)
        expr = parse_expression(pieces[0])
        symbol = sp.Symbol(pieces[1].strip()) if len(pieces) == 2 else (_symbols(expr)[0] if _symbols(expr) else variable)
        answer = sp.integrate(expr, symbol)
        return MathResult("Integration", _format(answer) + " + C",
            [f"Start with the integrand {_format(expr)}.", f"Integrate with respect to {symbol}.", f"Add the constant of integration C: {_format(answer)} + C."],
            sp.diff(answer, symbol) == expr).as_dict()

    if lowered.startswith(("solve ",)) or "=" in text:
        if text.count("=") != 1:
            raise MathInputError("For now, enter one equation at a time, such as 2*x + 5 = 15.")
        left_text, right_text = text.split("=", 1)
        left, right = parse_expression(left_text), parse_expression(right_text)
        equation = sp.Eq(left, right)
        syms = sorted((left - right).free_symbols, key=lambda symbol: symbol.name)
        if not syms:
            truth = sp.simplify(left - right) == 0
            answer = "True" if truth else "False"
            return MathResult("Equation check", answer,
                [f"Left side = {_format(left)}.", f"Right side = {_format(right)}.", "Compare both sides."],
                truth).as_dict()
        if len(syms) > 1:
            raise MathInputError("This first equation solver handles one unknown at a time. Simultaneous equations are a later milestone.")
        symbol = syms[0]
        solutions = sp.solve(equation, symbol)
        answer = ", ".join(f"{symbol} = {_format(value)}" for value in solutions) if solutions else "No solution"
        steps = [f"Start with {_format(left)} = {_format(right)}.", f"Move everything to one side: {_format(sp.expand(left-right))} = 0.", f"Solve for {symbol}.", f"Solution: {answer}."]
        verified = all(sp.simplify((left-right).subs(symbol, value)) == 0 for value in solutions)
        return MathResult("Equation solving", answer, steps, verified).as_dict()

    if lowered.startswith("expand "):
        expr = parse_expression(text)
        answer = sp.expand(expr)
        return MathResult("Expansion", _format(answer),
            [f"Start with {_format(expr)}.", "Multiply out the brackets and collect like terms.", f"Result: {_format(answer)}."],
            sp.expand(expr-answer) == 0).as_dict()

    if lowered.startswith(("factorise ", "factorize ")):
        expr = parse_expression(text)
        answer = sp.factor(expr)
        return MathResult("Factorisation", _format(answer),
            [f"Start with {_format(expr)}.", "Find common factors or factor the polynomial.", f"Result: {_format(answer)}."],
            sp.expand(answer-expr) == 0).as_dict()

    expr = parse_expression(text)
    if lowered.startswith("simplify "):
        topic, answer = "Simplification", sp.simplify(expr)
    else:
        topic, answer = ("Arithmetic", sp.simplify(expr)) if not expr.free_symbols else ("Algebraic expression", sp.simplify(expr))
    steps = [f"Interpret the expression: {_format(expr)}.", f"Simplify the expression: {_format(answer)}."]
    if not answer.free_symbols and answer.is_number:
        steps.append(f"Numerical result: {_format(answer)}.")
    return MathResult(topic, _format(answer), steps, sp.simplify(expr-answer) == 0,
                      exact=not bool(answer.has(sp.Float))).as_dict()
