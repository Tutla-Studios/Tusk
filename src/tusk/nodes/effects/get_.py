from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode

from tusk.discord_classes import *

import discord

class GetNode(Node):
    def __init__(self, token: Token):
        self.interpreter = token.interpreter
        self.token = token
        
    async def create(self):
        self.interpreter.debug_msg(self.token, "<- get (node) start")
        e = self.interpreter.expect_token("KEYWORD:item|KEYWORD:character|KEYWORD:channel|KEYWORD:server|KEYWORD:user|KEYWORD:member|KEYWORD:message|KEYWORD:role|KEYWORD:emoji|KEYWORD:category|KEYWORD:attachment|STRING")
        if e.type == "STRING":
            self.interpreter.expect_token("LOGIC:in")
            list_ = (await ExpressionNode(self.interpreter.next_token()).create()).value
            if type(list_) == str:
                self.value = list_.index(e.value)
            elif type(list_) == list:
                self.value = list_.index(e.value)
            elif type(list_) == dict:
                self.value = list_[e.value]
            else:
                raise Exception(f"get requires <string> or <list> or <dict> not {type(list_)}")
        elif e.value in ["item","character"]:
            self.interpreter.expect_token("KEYWORD:number")
            index = (await ExpressionNode(self.interpreter.next_token()).create()).value
            self.interpreter.expect_token("KEYWORD:of")
            list_ = (await ExpressionNode(self.interpreter.next_token()).create()).value
            if type(list_) == str:
                self.value = list_[int(index)-1]
            elif type(list_) == list:
                self.value = list_[int(index)-1]
            else:
                raise Exception(f"get requires <string> or <list> not {type(list_)}")
            return self
        elif e.value in ["channel","server","member","user","message","role","emoji","category","attachment"]:
            bot:discord.Client = self.interpreter.bot
            name = (await ExpressionNode(self.interpreter.next_token()).create()).value
            if e.value == "channel":
                if type(name) == int:
                    self.value = ChannelClass(await self.interpreter.bot.fetch_channel(int(name)))
                elif type(name) == str:
                    for guild in self.interpreter.bot.guilds:
                        channel = discord.utils.get(guild.channels, name=name)
                        if channel:
                            self.value = ChannelClass(channel)
                            break
                    else:
                        self.interpreter.error("ChannelNotFound", f"Channel with name '{name}' not found")
                else:
                    self.value = await to_tusk_object(self.interpreter.bot, name, "channel")
            elif e.value == "server":
                if type(name) == int:
                    self.value = GuildClass(await self.interpreter.bot.fetch_guild(int(name)))
                elif type(name) == str:
                    for guild in self.interpreter.bot.guilds:
                        if guild.name.lower() == name.lower():
                            self.value = GuildClass(guild)
                            break
                    else:
                        self.interpreter.error("GuildNotFound", f"Guild with name '{name}' not found")
            elif e.value == "user":
                    if type(name) == int:
                        self.value = UserClass(await self.interpreter.bot.fetch_user(int(name)))
                    elif type(name) == str:
                        for user in self.interpreter.bot.users:
                            if user.name.lower() == name.lower():
                                self.value = UserClass(user)
                                break
                        else:
                            self.interpreter.error("UserNotFound", f"User with name '{name}' not found")
            elif e.value == "member":
                self.interpreter.expect_token("LOGIC:in")
                server = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild"))
                if type(name) == int or (type(name) == str and name.isdigit()):
                    self.value = UserClass(await server.fetch_member(int(name)))
                elif type(name) == str:
                    # By user name first, then by the name shown in the server.
                    wanted = name.lower()
                    member = next((m for m in server.members if m.name.lower() == wanted), None) \
                        or next((m for m in server.members if m.display_name.lower() == wanted), None)
                    if member:
                        self.value = UserClass(member)
                    else:
                        self.interpreter.error("MemberNotFound", f"Member with name '{name}' not found", notes=["Possible Fix: finding members by name needs the Server Members intent turned on for your bot"])
                else:
                    self.value = UserClass(await to_discord_object(self.interpreter.bot, name, "user"))
                    
            elif e.value == "message":
                    if type(name) == int:
                        if self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value == "in":
                            self.interpreter.expect_token("LOGIC:in")
                            self.interpreter.expect_token("KEYWORD:channel")
                            channel = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "channel"))
                            self.value = MessageClass(await channel.fetch_message(int(name)))
                        else:
                            for channel in self.interpreter.bot.channels:
                                message = discord.utils.get(channel.messages, content=name)
                                if message:
                                    self.value = MessageClass(message)
                                    break
                            else:
                                self.interpreter.error("MessageNotFound", f"Message with id '{name}' not found")
                    elif type(name) == str:
                        for channel in self.interpreter.bot.channels:
                            message = discord.utils.get(channel.messages, content=name)
                            if message:
                                self.value = MessageClass(message)
                                break
                        else:
                            self.interpreter.error("MessageNotFound", f"Message with content '{name}' not found")

            elif e.value == "role":
                    if type(name) == int:
                        self.interpreter.expect_token("LOGIC:in")
                        server = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild"))
                        for role in server.roles:
                            if role.id == name:
                                self.value = RoleClass(role)
                                break
                        else:
                            self.interpreter.error("RoleNotFound", f"Role with id '{str(name)}' not found")
                    elif type(name) == str:
                        self.interpreter.expect_token("LOGIC:in")
                        server = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild"))
                        for role in server.roles:
                            if role.name.lower() == name.lower():
                                self.value = RoleClass(role)
                                break
                        else:
                            self.interpreter.error("RoleNotFound", f"Role with name '{name}' not found")
            elif e.value == "emoji":
                    if type(name) == int:
                        self.interpreter.expect_token("LOGIC:in")
                        server = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild"))
                        for emoji in server.emojis:
                            if emoji.id == name:
                                self.value = EmojiClass(emoji)
                                break
                        else:
                            self.interpreter.error("EmojiNotFound", f"Emoji with id '{str(name)}' not found")
                    elif type(name) == str:
                        self.interpreter.expect_token("LOGIC:in")
                        server = (await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild"))
                        for emoji in server.emojis:
                            if emoji.name.lower() == name.lower():
                                self.value = EmojiClass(emoji)
                                break
                        else:
                            self.interpreter.error("EmojiNotFound", f"Emoji with name '{name}' not found")

            elif e.value == "category":
                if type(name) == int or (type(name) == str and name.isdigit()):
                    category = await self.interpreter.bot.fetch_channel(int(name))
                    if type(category) == discord.CategoryChannel:
                        self.value = CategoryClass(category)
                    else:
                        self.interpreter.error("CategoryNotFound", f"'{name}' is a channel, not a category")
                elif type(name) == str:
                    # `get category "Info" in event_server`, or in every server the bot is in.
                    if self.interpreter.get_next_token() and self.interpreter.get_next_token().type == "LOGIC" and self.interpreter.get_next_token().value == "in":
                        self.interpreter.next_token()
                        guilds = [await to_discord_object(self.interpreter.bot, (await ExpressionNode(self.interpreter.next_token()).create()).value, "guild")]
                    else:
                        guilds = self.interpreter.bot.guilds
                    for guild in guilds:
                        category = next((c for c in guild.categories if c.name.lower() == name.lower()), None)
                        if category:
                            self.value = CategoryClass(category)
                            break
                    else:
                        self.interpreter.error("CategoryNotFound", f"Category with name '{name}' not found")
                else:
                    self.value = await to_tusk_object(self.interpreter.bot, await to_discord_object(self.interpreter.bot, name, "category"), "category")
            elif e.value == "attachment":
                attachment = name
                if type(attachment) == AttachmentClass:
                    ratch:discord.Attachment = attachment.properties["python"]
                    self.value = await ratch.read()
                else:
                    self.interpreter.error("InvalidAttachment", f"Attachment {attachment} is not a valid attachment, it should be an attachcment from a message so ontent can be extracted.")
            else:
                self.interpreter.error("InvalidGet", f"Check documentation for correct usage of get")
        else:
            self.interpreter.error("InvalidGet", f"Check documentation for correct usage of get")
        self.interpreter.debug_msg(self.token, "<- get (node) end")
        return self