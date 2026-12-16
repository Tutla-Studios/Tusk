import dbutil


from tusk.token import Token
from tusk.node import Node
from tusk.discord_classes import quick_convert_dsc, is_discord_object, is_tusk_object

class DBNode(Node):
    """
    @tusk.effect setDBData getDBData deleteDBData getDB printDB deleteDB createDB
    Stores data that stays after the bot restarts. Every database has an id: a name, a number, or a
    Discord object like a user or a server, which uses its id. So `setDBData for event_user` keeps data for
    that one user. `for` is optional.
    @tusk.group databases
    @tusk.syntax createDB for <id>
    @tusk.syntax setDBData for <id> <key> <value>
    @tusk.syntax getDBData for <id> <key>
    @tusk.syntax deleteDBData for <id> <key>
    @tusk.syntax getDB for <id>
    @tusk.syntax printDB for <id>
    @tusk.syntax deleteDB for <id>
    @tusk.returns the value for getDBData, the whole database for getDB and printDB
    @tusk.example
        on message
            set count to getDBData for event_user "messages"
            if count is nothing then
                set count to 0
            end
            setDBData for event_user "messages" count + 1
        end
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        if self.interpreter.get_next_token().value == "for":
            self.interpreter.next_token()
        id = (await ExpressionNode(self.interpreter.next_token()).create()).value

        if is_discord_object(id) or is_tusk_object(id):
            id = quick_convert_dsc(id)

        if id == None:
            self.interpreter.error("InvalidDatabaseID", f"Invalid database ID: {id}", notes=["Possible Fix: Make sure the ID is a valid integer/name/discord object"])

        if type(id) in [str,int]:
            id = str(id)
        else:
            id = str(id.id)

        if self.token.value == "setDBData":
            name = (await ExpressionNode(self.interpreter.next_token()).create()).value
            val = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.value = dbutil.set_data(id,name,val)
        elif self.token.value == "getDBData":
            name = (await ExpressionNode(self.interpreter.next_token()).create()).value
            val = dbutil.get_data(id,name)
            self.value = val
        elif self.token.value == "deleteDBData":
            name = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.value = dbutil.delete_data(id,name)
        elif self.token.value == "getDB":
            self.value = dbutil.get_db(id)
        elif self.token.value == "printDB":
            self.value = dbutil.get_db(id)
            print(self.value)
        elif self.token.value == "deleteDB":
            self.value = dbutil.delete_db(id)
        elif self.token.value == "createDB":
            self.value = dbutil.create_db(id)
        else:
            self.interpreter.error("InvalidDBOperation", f"Invalid database operation: {self.token.value}", notes=["Possible Fix: Make sure the operation is valid"])
        return self