import discord

from tusk.node import Node
from tusk.token import Token

from tusk.discord_classes import *

class CreateNode(Node):
    """
    @tusk.effect create
    Makes a text channel or a role in a server, or an attachment from a file or an embed to send later. A
    role can be given a color after `with`.

    An [embed](/tusk/reference/types#embed) is the box of formatted text that bots send. `create embed` only
    makes it: send it afterwards with `with embed as` on [send, edit or reply](#send-edit-reply). Its title after
    `named` can be left out. After `with` come its parts, joined by `and`: `description`, `color`, `url`
    (the link the title opens), `author`, `footer`, `image` and `thumbnail` (links to pictures), and
    `field <name> as <value>`, as many as you like. `inline field` puts a field beside the one before it. A
    color is a color word, a hex code like `#3498db` or a number. Any part can be changed before sending with
    `set`, like `set card's footer to "Updated"`.
    @tusk.group server
    @tusk.syntax create channel named <name> in <server>
    @tusk.syntax create role named <name> in <server>
    @tusk.syntax create role named <name> in <server> with color <color>
    @tusk.syntax create attachment named <file name> as <path>
    @tusk.syntax create embed named <title>
    @tusk.syntax create embed named <title> with description <text> and color <color> and footer <text>
    @tusk.syntax create embed with field <name> as <value> and inline field <name> as <value>
    @tusk.returns the [channel](/tusk/reference/types#channel), [role](/tusk/reference/types#role), [attachment](/tusk/reference/types#attachment) or [embed](/tusk/reference/types#embed) it made
    @tusk.example
        set vip to create role named "VIP" in event_server with color purple

        set card to create embed named "Rules" with description "Be kind and have fun" and color #3498db and field "Spam" as "Not allowed" and footer "Thanks for reading"
        send "Please read these:" to event_channel with embed as card
    """
    def __init__(self, token: Token):
        self.token = token
        self.interpreter = token.interpreter

    async def create(self): # TODO: Add Permission Support, emoji support
        from tusk.nodes.expressions import ExpressionNode
        if self.interpreter.get_next_token().value == "embed":
            self.interpreter.next_token()
            self.value = await self.create_embed()
            return self
        print(self.interpreter.get_next_token(), "eeeeeeeeeeeeeeeeeeeeeeeeeeeeee")
        to_create = self.interpreter.expect_token("KEYWORD:channel|KEYWORD:role|KEYWORD:emoji|KEYWORD:attachment").value
        self.interpreter.expect_token("KEYWORD:named")
        name = (await ExpressionNode(self.interpreter.next_token()).create()).value
        if to_create != "attachment":
            self.interpreter.expect_token("LOGIC:in")
            guild = (await ExpressionNode(self.interpreter.next_token()).create()).value
            guild:discord.Guild = await to_discord_object(self.interpreter.bot,guild,"guild")
            if guild is None:
                self.interpreter.error("GuildNotFound",f"Guild {guild} not found")
            if to_create == "channel":

                c = await guild.create_text_channel(name)
                self.value = ChannelClass(c)
            elif to_create == "role":
                color = None
                if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "with":
                    self.interpreter.next_token()
                    while self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value in ["color"]:
                        typ = self.interpreter.next_token()
                        if typ.value == "color":
                            color = self.interpreter.next_token()
                            if color.type == "COLOR":
                                color = color.value
                            else:
                                self.interpreter.error("InvalidColor",f"Color {color} is not a color")
                        
                        if self.interpreter.get_next_token().value != "and":
                            break
                if guild is None:
                    self.interpreter.error("GuildNotFound",f"Guild {guild} not found")
                if color is None:
                    color = 0x000000
                e = await guild.create_role(name=name,color=color)
                self.value = RoleClass(e)
            elif to_create == "emoji":
                # coming soon
                pass
            else:
                self.interpreter.error("UnexpectedToken",f"Expected channel|role|emoji got {to_create}")
        else:
            print("yeee")
            self.interpreter.expect_token("KEYWORD:as")
            path = (await ExpressionNode(self.interpreter.next_token()).create()).value
            if type(path) == str:
                file = discord.File(path,filename=name)
                self.value = AttachmentClass(file)
            else:
                self.interpreter.error("InvalidPath",f"Path {path} is not a string")

        return self

    EMBED_PARTS = ["description", "color", "colour", "url", "author", "footer", "image", "thumbnail", "field", "inline"]

    async def create_embed(self):
        """create embed [named <title>] [with <part> <value> and <part> <value> ...]"""
        from tusk.nodes.expressions import ExpressionNode
        parts = {"title": None, "fields": []}
        if self.interpreter.get_next_token().value == "named":
            self.interpreter.next_token()
            parts["title"] = (await ExpressionNode(self.interpreter.next_token()).create()).value
        if self.interpreter.get_next_token().value == "with":
            self.interpreter.next_token()
            while self.interpreter.get_next_token().value in self.EMBED_PARTS:
                part = self.interpreter.next_token().value
                if part in ["field", "inline"]:
                    inline = part == "inline"
                    if inline and self.interpreter.next_token().value != "field":
                        self.interpreter.error("InvalidEmbed", "Expected `field` after `inline`", notes=["Possible Fix: write `inline field \"name\" as \"value\"`"])
                    name = (await ExpressionNode(self.interpreter.next_token()).create()).value
                    self.interpreter.expect_token("KEYWORD:as", notes=["Possible Fix: a field needs a name and a value, like `field \"Level\" as 5`"])
                    value = (await ExpressionNode(self.interpreter.next_token()).create()).value
                    parts["fields"].append({"name": name, "value": value, "inline": inline})
                elif part in ["color", "colour"]:
                    token = self.interpreter.next_token()
                    value = token.value if token.type == "COLOR" else (await ExpressionNode(token).create()).value
                    if to_embed_color(value) is None:
                        self.interpreter.error("InvalidColor", f"{value} is not a color", notes=["Possible Fix: use a color word like blue, a hex code like #3498db, or a number"])
                    parts["color"] = value
                else:
                    parts[part] = (await ExpressionNode(self.interpreter.next_token()).create()).value
                if self.interpreter.get_next_token().value != "and":
                    break
                self.interpreter.next_token()
        embed = EmbedClass(discord.Embed())
        for name, value in parts.items():
            embed.properties[name] = value
        embed.value = parts["title"]
        try:
            embed.to_discord()
        except (ValueError, TypeError) as e:
            self.interpreter.error("InvalidEmbed", str(e))
        return embed
