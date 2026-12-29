"""
Helpers for running and skipping the code inside a block (an if, a loop, a while), so `break`,
`return` and errors stop at the right place, even from inside another block.
"""


def set_pos(interpreter, pos):
    interpreter.pos = pos
    interpreter.current_token = interpreter.tokens[pos]


def stopping(interpreter):
    """True once a `return`, a `break` or an error means the rest of the block must not run."""
    return interpreter.end_found or getattr(interpreter, "breaking", False)


def skip_block(interpreter):
    """Moves past the rest of the current block, through its own `end`, counting the blocks inside it."""
    depth = 0
    while True:
        if interpreter.get_next_token() is None:
            interpreter.error("SyntaxError", "A block is missing its `end`", notes=["Possible Fix: close every if, loop, while, function and on with `end`"])
            return False
        token = interpreter.next_token()
        if token.type == "STRUCTURE":
            depth += 1
        elif token.type == "ENDSTRUCTURE":
            if depth == 0:
                return True
            depth -= 1


async def run_block(interpreter):
    """Runs the statements of the current block through its own `end`. On a `return`, a `break` or an
    error it stops and skips the rest of the block, so the caller is left just after the `end`."""
    from tusk.nodes.statement import StatementNode
    while True:
        nxt = interpreter.get_next_token()
        if nxt is None:
            interpreter.error("SyntaxError", "A block is missing its `end`", notes=["Possible Fix: close every if, loop, while, function and on with `end`"])
            return
        if nxt.type == "ENDSTRUCTURE":
            interpreter.next_token()
            return
        await StatementNode(interpreter.next_token()).create()
        if stopping(interpreter):
            skip_block(interpreter)
            return
