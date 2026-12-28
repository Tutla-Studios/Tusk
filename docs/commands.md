---
title: "Built-in commands"
summary: "The slash commands every TuSK bot comes with, and which ones only owners can use."
created: "2026-12-28"
updated: "2026-12-28"
isdoc: true
---

Every TuSK bot comes with a set of slash commands for running it from Discord. They load when `preinstalled_commands` is `true` in [config.json](/tusk/setup), which it is by default. Most of them are for owners only: put your user ID in `owners` first, or Discord will tell you that you can't use them.

## For everyone

| Command | What it does |
| --- | --- |
| `/ping` | shows the bot's latency |
| `/version` | shows the bot's version from `config.json` |
| `/changelog` | shows what's new in this version of TuSK |

## Scripts (owners)

| Command | What it does |
| --- | --- |
| `/scripts open` | opens the script panel, with buttons to add, remove, enable, disable and open scripts |
| `/scripts list` | lists the files in your scripts folder |
| `/scripts compile <script>` | runs one script again, such as `/scripts compile welcome` for `scripts/welcome.tusk` |
| `/scripts test` | opens a box where you type TuSK code and run it straight away; you can pick a channel and a member for it to use |
| `/scripts remove_associated_data <script>` | removes the events and data a script left behind, which you'll want after disabling it |
| `/reload` | loads the scripts folder and `config.json` again |

The script panel's Add Script button takes a file name ending in `.tusk`, or `.tuskcmd` for a [slash command](/tusk/scripting#slash-commands), and the code to put in it. Disabling a script puts `--` in front of its name, so TuSK skips it.

## Panel (owners)

| Command | What it does |
| --- | --- |
| `/panel tuskfetch` | shows the bot's version, debug mode and owners, like neofetch for TuSK |
| `/panel rpc` | lists the bot's statuses, with buttons to add or remove one |
| `/setup` | links to [Setting up your bot](/tusk/setup) |

## Packages (owners)

| Command | What it does |
| --- | --- |
| `/wimp install <package>` | installs a [Wimp](/tusk/wimp) package |
| `/wimp uninstall <package>` | removes one |
| `/wimp list [page]` | lists the packages you have installed, 10 to a page |
| `/wimp search <package> [source]` | finds packages by name, in the official source unless you name another |
| `/wimp source <name> [url] [branch]` | adds a package source, or removes it if you already have one with that name |
| `/wimp list_sources` | lists your package sources |

## Text commands (owners)

These start with the `command_prefix` from `config.json`, which is `tusk.` unless you change it:

- `tusk.reload_commands` loads your `.tuskcmd` slash commands again and registers them with Discord, so a new or changed command shows up without a restart.
- `tusk.jsk` is [Jishaku](https://github.com/Gorialis/jishaku), a debugging tool for bot owners, when `jsk` is `true`.
