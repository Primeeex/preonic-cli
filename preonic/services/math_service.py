"""Math utilities service."""

from __future__ import annotations

import ast
import math
import operator as _op
import re
from typing import Any

from preonic.exceptions import CommandError

__all__ = [
    "MathService",
]

_SAFE_OPS: dict[str, Any] = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
    "pow": pow,
    "sqrt": math.sqrt,
    "log": math.log,
    "log2": math.log2,
    "log10": math.log10,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "ceil": math.ceil,
    "floor": math.floor,
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "inf": math.inf,
}

_SAFE_NODES: set[type[ast.AST]] = {
    ast.Expression,
    ast.Constant,
    ast.BinOp,
    ast.UnaryOp,
    ast.Call,
    ast.Name,
    ast.Load,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.Mod,
    ast.FloorDiv,
    ast.UAdd,
    ast.USub,
    ast.keyword,
}

_BINARY_OPS: dict[type[ast.operator], Any] = {
    ast.Add: _op.add,
    ast.Sub: _op.sub,
    ast.Mult: _op.mul,
    ast.Div: _op.truediv,
    ast.Pow: _op.pow,
    ast.Mod: _op.mod,
    ast.FloorDiv: _op.floordiv,
}

_UNARY_OPS: dict[type[ast.unaryop], Any] = {
    ast.UAdd: _op.pos,
    ast.USub: _op.neg,
}


class MathService:
    """Safe math expression evaluator and number theory utilities."""

    @staticmethod
    def evaluate(expression: str) -> float:
        """Safely evaluate a math expression using AST whitelisting.

        Allowed: +, -, *, /, **, %, //, parentheses, numbers, and a set of
        whitelisted math functions/constants (abs, round, min, max, sqrt, ...).
        """
        if not expression or not expression.strip():
            raise CommandError("Expression must not be empty.")

        sanitized = expression.strip()
        if not re.fullmatch(r"[\d\s+\-*/().,%a-zA-Z_]+", sanitized):
            raise CommandError("Expression contains disallowed characters.")

        try:
            tree = ast.parse(sanitized, mode="eval")
        except SyntaxError as exc:
            raise CommandError(f"Invalid expression syntax: {exc}") from exc

        MathService._validate_node(tree)
        result = MathService._eval_node(tree.body)
        return float(result)

    @staticmethod
    def _validate_node(node: ast.AST) -> None:
        """Recursively ensure every AST node is in the whitelist."""
        for _field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        MathService._validate_node(item)
            elif isinstance(value, ast.AST):
                if type(value) not in _SAFE_NODES:
                    raise CommandError(f"Disallowed expression element: {type(value).__name__}")
                MathService._validate_node(value)

    @staticmethod
    def _eval_node(node: ast.expr) -> float | int:
        """Evaluate an allowed AST node."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise CommandError(f"Unsupported constant type: {type(node.value).__name__}")

        if isinstance(node, ast.BinOp):
            left = MathService._eval_node(node.left)
            right = MathService._eval_node(node.right)
            op_func = _BINARY_OPS.get(type(node.op))
            if op_func is None:
                raise CommandError(f"Unsupported operator: {type(node.op).__name__}")
            return op_func(left, right)  # type: ignore[no-any-return]

        if isinstance(node, ast.UnaryOp):
            operand = MathService._eval_node(node.operand)
            op_func = _UNARY_OPS.get(type(node.op))
            if op_func is None:
                raise CommandError(f"Unsupported unary operator: {type(node.op).__name__}")
            return op_func(operand)  # type: ignore[no-any-return]

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise CommandError("Only direct function calls are allowed.")
            func_name = node.func.id
            func = _SAFE_OPS.get(func_name)
            if func is None:
                raise CommandError(f"Unknown function: {func_name}")
            args = [MathService._eval_node(a) for a in node.args]
            kwargs: dict[str, float | int] = {
                kw.arg: MathService._eval_node(kw.value)
                for kw in node.keywords
                if kw.arg is not None
            }
            return func(*args, **kwargs)  # type: ignore[no-any-return]

        if isinstance(node, ast.Name):
            val = _SAFE_OPS.get(node.id)
            if val is None:
                raise CommandError(f"Unknown name: {node.id}")
            if not isinstance(val, (int, float)):
                raise CommandError(f"'{node.id}' is a function, not a constant.")
            return val

        raise CommandError(f"Unsupported expression element: {type(node).__name__}")

    @staticmethod
    def is_prime(n: int) -> bool:
        """Return True if *n* is a prime number."""
        if n < 2:
            return False
        if n < 4:
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False
        i = 5
        while i * i <= n:
            if n % i == 0 or n % (i + 2) == 0:
                return False
            i += 6
        return True

    @staticmethod
    def primes_up_to(n: int) -> list[int]:
        """Return all primes up to *n* using the Sieve of Eratosthenes."""
        if n < 2:
            return []
        sieve = [True] * (n + 1)
        sieve[0] = sieve[1] = False
        for i in range(2, int(n**0.5) + 1):
            if sieve[i]:
                for j in range(i * i, n + 1, i):
                    sieve[j] = False
        return [i for i, is_p in enumerate(sieve) if is_p]

    @staticmethod
    def factorial(n: int) -> int:
        """Compute *n* factorial with validation."""
        if n < 0:
            raise CommandError("Factorial is not defined for negative numbers.")
        if n > 170:
            raise CommandError("Number too large for factorial (max 170).")
        return math.factorial(n)

    @staticmethod
    def gcd(a: int, b: int) -> int:
        """Return the greatest common divisor of *a* and *b*."""
        return math.gcd(a, b)

    @staticmethod
    def lcm(a: int, b: int) -> int:
        """Return the least common multiple of *a* and *b*."""
        if a == 0 or b == 0:
            return 0
        return abs(a * b) // math.gcd(a, b)

    @staticmethod
    def fibonacci(n: int) -> list[int]:
        """Return the first *n* Fibonacci numbers."""
        if n <= 0:
            return []
        if n == 1:
            return [0]
        fibs: list[int] = [0, 1]
        for _ in range(2, n):
            fibs.append(fibs[-1] + fibs[-2])
        return fibs[:n]

    @staticmethod
    def percentage(value: float, total: float) -> float:
        """Calculate what percentage *value* is of *total*."""
        if total == 0:
            raise CommandError("Total cannot be zero.")
        return round((value / total) * 100, 4)

    @staticmethod
    def convert_base(value: str, from_base: int, to_base: int) -> str:
        """Convert *value* from one base to another.

        Supported from_base/to_base: 2-36.
        """
        if not 2 <= from_base <= 36 or not 2 <= to_base <= 36:
            raise CommandError("Base must be between 2 and 36.")

        negative = value.startswith("-")
        s = value.lstrip("-") if negative else value

        try:
            num = int(s, from_base)
        except ValueError:
            raise CommandError(f"'{value}' is not a valid base-{from_base} number.") from None

        if num == 0:
            return "0"

        digits = "0123456789abcdefghijklmnopqrstuvwxyz"
        result: list[str] = []
        n = abs(num)
        while n > 0:
            n, rem = divmod(n, to_base)
            result.append(digits[rem])

        out = "".join(reversed(result))
        return f"-{out}" if negative else out
