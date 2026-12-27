import os
from cog_core import *
import asyncio

from tusk.discord_classes import *
from tusk.interpreter import Interpreter
import logger
import inspect
import re

PARAM_TYPES = {
    "STRING": str,
    "TEXT": str,
    "INTEGER": int,
    "NUMBER": float,
    "BOOL": bool,
    "BOOLEAN": bool,
    "USER": discord.Member,
    "MEMBER": discord.Member,
    "CHANNEL": discord.TextChannel,
    "ROLE": discord.Role,
}


def parse_parameter(command_name, param):
    """A slash command option: `name` (text), `TYPE:name` or `name:TYPE`, like `who:USER`."""
    parts = param.split(":")
    if len(parts) == 1:
        name, type_ = parts[0], "STRING"
    elif len(parts) == 2:
        if parts[0].upper() in PARAM_TYPES:
            type_, name = parts[0].upper(), parts[1]
        elif parts[1].upper() in PARAM_TYPES:
            name, type_ = parts[0], parts[1].upper()
        else:
            raise Exception(f"Invalid parameter for command '{command_name}': {param}. Types are {', '.join(PARAM_TYPES)}")
    else:
        raise Exception(f"Invalid parameter for command '{command_name}': {param}")
    name = name.lower()
    if not re.fullmatch(r"[a-z0-9_-]{1,32}", name):
        raise Exception(f"Invalid parameter name for command '{command_name}': {name}. Use up to 32 lowercase letters, digits, - and _")
    from tusk.lexer import KEYWORDS, EFFECTS, STRUCTURES, TYPES_
    if name in KEYWORDS or name in EFFECTS or name in STRUCTURES or name.upper() in TYPES_ or name in ("and", "or", "not", "in", "is", "end", "true", "false", "nothing"):
        raise Exception(f"Parameter '{name}' of command '{command_name}' is a TuSK word, so a script couldn't read it. Pick another name")
    return name, type_


def to_tusk_value(value):
    if isinstance(value, (discord.Member, discord.User)):
        return UserClass(value)
    if isinstance(value, discord.Role):
        return RoleClass(value)
    if isinstance(value, discord.abc.GuildChannel):
        return ChannelClass(value)
    return value


def options_from_interaction(interaction, command_info):
    """The option values from the raw interaction, for when the command wasn't run through discord.py's tree."""
    options = {o.get("name"): o.get("value") for o in (interaction.data or {}).get("options", []) if isinstance(o, dict)}
    values = {}
    for name, type_ in command_info["parameters"]:
        raw = options.get(name)
        if raw is None:
            continue
        if type_ in ("USER", "MEMBER"):
            raw = (interaction.guild.get_member(int(raw)) if interaction.guild else None) or interaction.client.get_user(int(raw)) or raw
        elif type_ == "CHANNEL":
            raw = interaction.client.get_channel(int(raw)) or raw
        elif type_ == "ROLE":
            raw = (interaction.guild.get_role(int(raw)) if interaction.guild else None) or raw
        values[name] = raw
    return values

class CommandSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.commands = {}
        self.load_commands()



    def load_commands(self):
        for filename in os.listdir("scripts"):
            if filename.endswith(".tuskcmd"):
                if not filename.startswith("--"):
                    try:
                        with open(os.path.join("scripts", filename), "r") as f:
                            declaration = f.readline().strip()
                            if declaration.startswith("/"):
                                parts = declaration[1:].split(" ", 1)
                                command_name = parts[0]
                            
                                if len(parts) > 1:
                                    rest = parts[1]
                                    if rest.startswith('"'):
                                        desc_end = rest.find('"', 1)
                                        if desc_end != -1:
                                            description = rest[1:desc_end]
                                            parameters = rest[desc_end + 1:].strip()
                                        else:
                                            description = ""
                                            parameters = rest
                                    else:
                                        description = ""
                                        parameters = rest
                                else:
                                    description = ""
                                    parameters = ""
                            else:
                                raise Exception(f"Invalid command: {filename}")

                            params = []
                            for param in parameters.split(" "):
                                if param:  # Skip empty parameters
                                    params.append(parse_parameter(command_name, param))
                        
                            self.commands[command_name] = {
                                "name": command_name,
                                "file": os.path.join("scripts", filename),
                                "description": description,
                                "parameters": params
                            }
                    except Exception as e:
                        # One broken command file shouldn't take the bot's other commands down with it.
                        print(f"Skipped command {filename}: {e}")

    async def register_commands(self):
        self.load_commands()
        for command_name, command_info in self.commands.items(): # loops all command data
            async def make_command_func(cmd_info): # command parameter registration
                # discord.py reads a command's options from its callback's signature, so build one
                # with a parameter for each option in the .tuskcmd file's first line.
                async def command_func(interaction: discord.Interaction, **values):
                    await self.execute_command(interaction, cmd_info, values)

                command_func.__signature__ = inspect.Signature(
                    [inspect.Parameter("interaction", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=discord.Interaction)]
                    + [inspect.Parameter(name, inspect.Parameter.KEYWORD_ONLY, annotation=PARAM_TYPES[type_])
                       for name, type_ in cmd_info["parameters"]]
                )
                command = app_commands.Command(
                    name=cmd_info["name"],
                    description=cmd_info["description"] or cmd_info["name"],
                    callback=command_func,
                )
                return command

            command_func = await make_command_func(command_info)
            self.bot.tree.add_command(command_func)
        print("Syncing")
        if len(self.commands.items()) > 0:
            await self.bot.tree.sync()
        print("Registered commands")
    async def execute_command(self, interaction: discord.Interaction, command_info: dict, values=None):
        await interaction.response.defer()

        try:
            interpreter = Interpreter()
            interpreter.setup(
                bot=self.bot,
                file=command_info["file"],
                is_cmd=True
            )

            interpreter.data["vars"]["ctx_channel"] = ChannelClass(interaction.channel)
            interpreter.data["vars"]["ctx_guild"] = GuildClass(interaction.guild)
            interpreter.data["vars"]["ctx_user"] = UserClass(interaction.user)
            interpreter.data["vars"]["ctx"] = ContextClass(interaction)
            if values is None:
                values = options_from_interaction(interaction, command_info)
            for name, _type in command_info["parameters"]:
                interpreter.data["vars"][name] = to_tusk_value(values.get(name))
            await interpreter.compile()

        except Exception as e:
            await interaction.followup.send(f"Error executing command: {str(e)}")
            import traceback; traceback.print_exc()

    @commands.command()
    @owner_only()
    async def reload_commands(self, ctx):
        self.commands.clear()
        self.bot.tree.clear_commands()
        
        self.load_commands()
        await self.register_commands()
        
        await ctx.send("Commands reloaded successfully!")

async def setup(bot):
    cog = CommandSystem(bot)
    await cog.register_commands()
    await bot.add_cog(cog) 