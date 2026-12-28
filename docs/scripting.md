---
title: "Scripting"
summary: "Where scripts live, the script panel, and running a script without Discord."
created: "2026-12-16"
updated: "2026-12-28"
isdoc: true
---

**What are skripts?**
Skripts are scripts that let you make bots in Discord. Its written in Tusk (I'm pretty sure you already know that)

**How to manage your scripts**
Before you create your first script, you'll first want to understand how to manage it. All scripts that will run will be in the `scripts` directory (the scripts directory will be where you installed it- `your_directory/tusk/scripts/`). \

Putting "--" before a script will ignore it (disable it), but you'll still have to remove its associated data with `/scripts remove_associated_data`. You can enable it back again by removing the -- but you'll have to compile it again on your own with `/scripts compile`. This process can be simplified with the Script Panel. All the commands that come with your bot are on [Built-in commands](/tusk/commands).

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

## Embeds

An embed is the box of formatted text that bots send, with a colored strip down its side. In TuSK you make one with `create embed` first, then attach it when you send, edit or reply with `with embed as`:

```lua
on message
    if event_message's content is "!rules" then
        set card to create embed named "Server rules" with description "Please read these" and color #3498db and field "Be kind" as "No insults or spam" and inline field "Ages" as "13+" and inline field "Language" as "English" and footer "Thanks for reading"
        send "Welcome!" to event_channel with embed as card
    end
end
```

The title after `named` can be left out. After `with`, join the parts with `and`:

- `description`: the text under the title
- `color`: a color word like `blue`, a hex code like `#3498db`, or a number
- `url`: a link that the title opens
- `author`: a name shown above the title
- `footer`: small text at the bottom
- `image` and `thumbnail`: links to a big picture at the bottom and a small one in the top corner
- `field <name> as <value>`: a heading with text under it, as many as you like; `inline field` puts it beside the field before it

An embed is a variable like any other, so you can change it before sending it, and send it more than once. A field can be added later as a tson:

```lua
set card's title to "Updated rules"
set card's color to red
add {"name": "No ads", "value": "Ask a mod first", "inline": false} to card's fields
reply to event_message with "Changed:" with embed as card
```

An embed can also go without any text, as in `send card to event_channel`. To send several at once, give a list: `with embeds as [first, other]`, up to 10. Files and embeds go together with `and`: `with embed as card and file as "map.png"`. Embeds on messages people send are in `event_message's embeds`.

## The Script Panel

The script panel lets you manage your scripts within Discord! All you have to do is set your bot up and run `/scripts open` and get started!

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

`--exec-event <event>`: Runs the script's handlers for one event, such as `--exec-event ready`, after the script has run


Example execution:

```bash
src/compile.py "scripts/test.tusk" --debug --funcs --vars
```
