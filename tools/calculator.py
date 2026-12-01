import ast
import operator


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def evaluate(node):

    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return node.value

    if isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))

        if op is None:
            raise ValueError("Unsupported operator")

        return op(
            evaluate(node.left),
            evaluate(node.right)
        )

    if isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))

        if op is None:
            raise ValueError("Unsupported operator")

        return op(evaluate(node.operand))

    raise ValueError("Invalid expression")


def calculate(expression: str) -> dict:

    try:
        tree = ast.parse(expression, mode="eval")

        result = evaluate(tree.body)

        if not isinstance(result, (int, float)):
            raise ValueError("Invalid result")

        if abs(result) > 1e15:
            raise ValueError("Result too large")

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except (ValueError, TypeError, SyntaxError,
            ZeroDivisionError, OverflowError) as exc:

        return {
            "success": False,
            "message": str(exc)
        }