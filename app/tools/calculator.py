import ast
import operator

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class CalculatorError(Exception):
    pass


def _eval_node(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise CalculatorError("Разрешены только числа")
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.operand))
    raise CalculatorError(f"Недопустимая операция в выражении: {ast.dump(node)}")


def calculate(expression: str) -> float:
    """
    Безопасно вычисляет арифметическое выражение без использования eval() —
    разбирает выражение в AST и вычисляет только разрешённые узлы
    (числа, +, -, *, /, **, унарный минус).
    """
    try:
        tree = ast.parse(expression, mode="eval")
        return _eval_node(tree.body)
    except CalculatorError:
        raise
    except (SyntaxError, ZeroDivisionError, TypeError) as e:
        raise CalculatorError(f"Не удалось вычислить выражение: {e}") from e
