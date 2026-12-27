from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode
from tusk.variable import types_
class ConvertNode(Node):
    """
    @tusk.effect convert
    Turns a value into another type, like text into a number. The types are `NUMBER`, `STRING`, `BOOL`,
    `BOOLEAN`, `LIST`, `TSON` and `NOTHING`.
    @tusk.group text
    @tusk.syntax convert <value> to <type>
    @tusk.returns the value as the new type
    @tusk.example
        set amount to convert "42" to NUMBER
        print convert 7 to STRING + " days"
    """
    def __init__(self, token: Token):
        from tusk.variable import types_
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        val = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.interpreter.expect_token("KEYWORD:to")
        type_ = self.interpreter.next_token().value.upper()
        if type_ not in types_:
            self.interpreter.error("InvalidType", f"{type_} is not a type", notes=["Possible Fix: use NUMBER, STRING, BOOL, LIST, TSON or NOTHING"])
        try:
            self.value = convert_value(val, type_)
        except (ValueError, TypeError):
            self.interpreter.error("ConversionError", f"Can't convert {val!r} to {type_}")
        return self


def _whole(number):
    # 42.0 reads as 42, so counts and ids stay whole numbers.
    if type(number) == float and number.is_integer():
        return int(number)
    return number


def convert_value(val, type_):
    if type_ == "NUMBER":
        if type(val) in (int, bool):
            return int(val)
        if type(val) == float:
            return _whole(val)
        text = str(val).strip()
        try:
            return int(text)
        except ValueError:
            return _whole(float(text))
    if type_ == "STRING":
        if type(val) == bool:
            return "true" if val else "false"
        if val is None:
            return "nothing"
        return str(_whole(val))
    if type_ in ("BOOL", "BOOLEAN"):
        if type(val) == str and val.strip().lower() in ("true", "false"):
            return val.strip().lower() == "true"
        return bool(val)
    if type_ == "NOTHING":
        return None
    return types_[type_](val)