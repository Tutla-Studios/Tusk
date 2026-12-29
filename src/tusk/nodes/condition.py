from tusk.node import Node
from tusk.token import Token
from tusk.discord_classes import *

class ConditionNode(Node):
    def __init__(self,token:Token):
        self.interpreter = token.interpreter
        self.auto_eval = True
        self.token = token

        self.opposite = False

        if token.type == "LOGIC" and token.value=="not":
            self.opposite = True
            token = self.interpreter.next_token()
        
        self.token = token

    async def create(self):
        from tusk.nodes.expressions import ExpressionNode
        tkn1 = await ExpressionNode(self.token).create()
        if self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value != "not":
            # Worked out left to right, so `a or b or c` and `a and not b` work.
            value = tkn1.value
            while self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value != "not":
                operator = self.interpreter.next_token()
                negate = False
                if self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value == "not":
                    self.interpreter.next_token()
                    negate = True
                right = (await ExpressionNode(self.interpreter.next_token()).create()).value
                if operator.value in ("contains", "in") and negate:
                    self.interpreter.error("UnexpectedToken", f"`{operator.value} not` is not TuSK", notes=["Possible Fix: write `not a in b`"])
                if negate:
                    right = not right
                if operator.value in ("and", "&"):
                    value = bool(value) and bool(right)
                elif operator.value in ("or", "|"):
                    value = bool(value) or bool(right)
                elif operator.value == "contains":
                    value = right in value
                elif operator.value == "in":
                    value = value in right
            self.value = value
        elif self.interpreter.get_next_token().value in ["can", "cannot"]:
            """
            To check if the user/role has a permission we'll need:
            - permission name
            - channel
            - user/role

            So the syntax will be : if user|role can|cannot permission_name in channel

            So we'll be recieving the permission name as a keyword/string/permission token, the user/role has to be a UserClass or a RoleClass and the channel could be an id/str/channelclass
            Then we'll just check with the channel if the member has the permission
            """
            if self.interpreter.next_token().value == "cannot":
                # `cannot` flips the answer, on top of any `not` in front.
                self.opposite = not self.opposite
            permission_name = self.interpreter.next_token().value # permission_name
            obj = tkn1.value # user|role
            self.interpreter.expect_token("LOGIC:in")
            channel = (await ExpressionNode(self.interpreter.next_token()).create()).value # channel

            ########## Converting everything to a discord object ##########
            channel = await to_discord_object(self.interpreter.bot, channel, "channel")
            if not channel:
                self.interpreter.error("Invalid channel", f"The channel `{channel}` is invalid. Please use a valid channel.")

            if type(obj) == UserClass:
                obj = obj.properties["python"]
                if type(obj) != discord.Member:
                    self.interpreter.error("Invalid user", f"The user `{self.interpreter.next_token().value}` is NOT a member of a server. Please use a valid user.",notes=["Possible Fix: Try using `get` and provide a channel/server id to search the user or use a reference user like event_user where event_user is a member of a server","Possible Cause: Another probabl cause could be that you used event_user but the event_channel was a DM","Are you seeing this again? The first time you rpboably gave the user id or name and then corrected it to get but forgot to provide a channel or guild, so its a USER instead of a MEMBER, in rookie terms its as if your checking the user's profile from the friends tab, you can't see the roles of a specific server in there."])
            elif type(obj) == RoleClass:
                obj = obj.properties["python"]
            elif type(obj) in [discord.Member, discord.Role]:
                pass
            else:
                self.interpreter.error("Invalid user", f"The user/role `{str(obj)}` is invalid. Please use a valid user/role.",notes=["Possible Fix: Try using `get` and provide a channel/server id to search the user/role or use a reference user like event_user where event_user is a member of a server","Possible Cause: Another probabal cause could be that you used event_user but the event_channel was a DM"])

            ########## Checking if the user/role has the permission ##########
            if type(obj) == discord.Member:
                user = obj
                perms = channel.permissions_for(user)
                if not user:
                    self.interpreter.error("Invalid user", f"The user `{self.interpreter.next_token().value}` is invalid. Please use a valid user.")
            elif type(obj) == discord.Role:
                role:discord.Role = obj
                perms = channel.permissions_for(role)
            
            if permission_name in PermissionNames:
                if getattr(perms, permission_name):
                    self.value = True
                else:
                    self.value = False
            else:
                self.interpreter.error("Invalid permission name", f"The permission name `{permission_name}` is invalid. Please use a valid permission name.")
            
        else:
            self.value = bool(tkn1.value)
            self.type="1en"

        if self.opposite: 
            if self.value == True: self.value = False
            else: self.value = True

        

        return self