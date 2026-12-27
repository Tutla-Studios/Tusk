---
title: "Scripting"
summary: "Where scripts live, the script panel, and running a script without Discord."
created: "2026-12-16"
updated: "2026-12-27"
isdoc: true
---

**What are skripts?**
Skripts are scripts that let you make bots in Discord. Its written in Tusk (I'm pretty sure you already know that)

**How to manage your scripts**
Before you create your first script, you'll first want to understand how to manage it. All scripts that will run will be in the `scripts` directory (the scripts directory will be where you installed it- `your_directory/tusk/scripts/`). \

Putting "--" before a script will ignore it (disable it), but you'll still have to remove its associated data with `/remove_associated_data`.You can enable it back again by removing the -- but you'll have to compile it again on your own with `/compile`. This process can be simplified with the Script Panel

## Slash commands

A file that ends in `.tuskcmd` is one slash command. Its first line names the command and describes it, and the rest runs each time someone uses it. Send to `ctx` to answer:

```lua
/roll "Rolls a six-sided die"
set n to random number between 1 and 6
send "You rolled a " + convert n to STRING to ctx
```

After the description you can list options for people to fill in. Each one is a name, with its type after a colon: `STRING` (the default when you leave the type out), `INTEGER`, `NUMBER`, `BOOL`, `USER`, `MEMBER`, `CHANNEL` or `ROLE`. In the script, each option is a variable with the same name:

```lua
/hug "Hugs someone" who:USER note
send ctx_user's name + " hugs " + who's mention + ": " + note to ctx
```

Option names are lowercase, up to 32 characters, and can't be a TuSK word such as `times` or `message`. A command file with a mistake in its first line is skipped, and the bot's other commands still load.

## The Script Panel

The script panel lets you manage your scripts within Discord! All you have to do is set your bot up and run `/scripts` and get started!

In the menu you will be able to see, add/remove, enable/disable & compile scripts. All you have to do is click buttons!

## Executing Scripts without Discord

**Repeatedly initialzing your bot to test code will get you rate limited.** So it's best to test algorithmic code or code that doesn't use Discord function/effects seperately during development. 

TuSK comes with a feature just for this (or if you want to run TuSK as a language without the Discord Bot features), to use it just run `src/compile.py your_script.tusk`. It comes with some flags:

`--debug`: Enables debug mode, showing token parsing and execution steps
`--tokens`: Shows the tokens generated from lexical analysis
`--data`: Lists the compiled data (variables, events and functions)
`--vars`: Lists the generated variables
`--funcs`: Lists the generated functions
`--events`: Lists the generated events
`--event-executors`: Lists the generated event executors
`--return`: Shows the returned value


Example execution:

```bash
src/compile.py "scripts/test.tusk" --debug --funcs --vars
```
