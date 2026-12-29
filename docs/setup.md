---
title: "Setting up your bot"
summary: "Make yourself the owner of your bot and change its settings in config.json."
created: "2026-12-16"
updated: "2026-12-29"
isdoc: true
---

Assuming you have completed the instructions in the [installation guide](/tusk/install) you may now setup your bot. 

## Customizing TuSK

Before you write scripts you'll want to make yourself the owner of your bot, so you can run its panel and other owner commands from Discord. Everything is set in `config.json`, in the folder you installed TuSK in. A fresh install looks like this:

```json
{
    "debug": false,
    "owners": [],
    "jsk": true,
    "status": {
        "loop": [
            {"type": "online", "message": "TuSK for life!"},
            {"type": "listening", "message": "commands"}
        ]
    },
    "preinstalled_commands": true,
    "package_sources": {
        "wimp-official": {"url": "https://github.com/TutlaMC/wimp-packages", "branch": "main"}
    },
    "packages": {},
    "command_prefix": "tusk.",
    "version": "1.0.1"
}
```

| Setting | What it does |
| --- | --- |
| `debug` | `true` prints extra detail to the console while your scripts run |
| `owners` | the Discord user IDs allowed to use the owner commands, as numbers: `"owners": [19347908173920]` |
| `jsk` | `true` loads [Jishaku](https://github.com/Gorialis/jishaku), a debugging cog for owners, used with the command prefix (`tusk.jsk`) |
| `status` | the statuses the bot shows; it picks a new one from `loop` every minute |
| `preinstalled_commands` | `true` loads the [built-in commands](/tusk/commands) and your Wimp packages; `false` leaves the bot with only your own scripts and `.tuskcmd` commands |
| `package_sources` | where [Wimp](/tusk/wimp) looks for packages; the official source is there already |
| `packages` | the Wimp packages you have installed, kept up to date by `/wimp` |
| `command_prefix` | the prefix for text commands such as `tusk.reload_commands` |
| `version` | the version `/version` and `/panel tuskfetch` show |

To find your user ID, turn on Developer Mode in Discord's settings (under Advanced), then right-click your name and pick Copy User ID. Put it inside the square brackets of `owners`, then restart the bot. The bot reads `config.json` again every 10 minutes and whenever an owner runs `/reload`.

From here on you can use the [owner commands](/tusk/commands), such as `/panel tuskfetch` and `/scripts open`, to run your bot from Discord.

### Status

Each status in `status.loop` has a `type` and a `message`. The type is one of `online`, `idle`, `dnd` or `invisible` (`offline` is the same as `invisible`), which set the bot's status and show the message as Playing, or `playing`, `listening`, `watching` or `streaming`, which keep the bot online and show the message as that activity. An invisible bot shows no message. You can change the list here, or with `/panel rpc`, which shows the list and gives you buttons to add or remove a status (the add form takes `online`, `idle`, `dnd`, `invisible`, `playing` or `listening`).

## Scripting

To start scripting read [creating skripts](/tusk/scripting)
