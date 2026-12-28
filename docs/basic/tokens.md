---
title: "Tokens"
summary: "The building blocks the lexer turns a script into."
created: "2026-12-16"
updated: "2026-12-28"
isdoc: true
---

Tokens are the building blocks of the language. Before a script runs, TuSK's [lexer](https://stackoverflow.com/questions/11376089/what-is-the-purpose-of-a-lexer) (`src/tusk/lexer.py`) splits it into tokens, and the interpreter (`src/tusk/interpreter.py`) runs them one statement at a time.

- New lines don't matter to TuSK, except that they end a comment. You can split a long line, and you can put two statements on one line.
- **Comments:** `#` and everything after it on the line is skipped. A `#` followed by six hex digits, like `#3498db`, is a color and not a comment.
- `'s` straight after a word, as in `event_user's name`, is a property. Inside a string it stays as it is, so `"it's"` works.
- At the end of every script the lexer adds an `ENDSCRIPT` token.

These are the kinds of tokens:

| Token | Written as |
| --- | --- |
| `STRING` | `"your text here"` or `'your text here'` |
| `NUMBER` | `5`, `3.14`, `-2` |
| `BOOL` | `true`, `false` |
| `NOTHING` | `nothing` |
| `TYPE` | `NUMBER`, `STRING`, `BOOL`, `BOOLEAN`, `LIST`, `NOTHING`, `TSON` |
| `COLOR` | a color word like `red`, or a hex code like `#3498db` |
| `TIME` | `second`, `minute`, `hour` and the other [time units](/tusk/reference/values#time-units), with or without an s |
| `OPERATOR` | `+`, `-`, `*`, `/`, `%` |
| `COMPARISION` | `is`, `==`, `!=`, `<`, `>`, `<=`, `>=` |
| `LOGIC` | `and`, `or`, `not`, `in`, `contains`, `&`, `\|` |
| `EFFECT` | the name of an [effect](/tusk/reference/effects), like `set`, `send` or `wait` |
| `STRUCTURE` | `if`, `while`, `loop`, `function`, `on` |
| `ENDSTRUCTURE` | `end` |
| `BREAKSTRUCTURE` | `return`, `break` |
| `PROPERTY` | `'s` |
| `KEYWORD` | words that join an effect or a structure together, such as `to`, `then`, `as`, `with`, `in`, `named`, `times`, `that`, `do`; the full list is `KEYWORDS` in `lexer.py` |
| `IDENTIFIER` | any other word: the name of a variable or a function |
| `LEFT_PAR`, `RIGHT_PAR`, `LEFT_SQUARE`, `RIGHT_SQUARE`, `LEFT_CURLY`, `RIGHT_CURLY` | `(` `)`, `[` `]`, `{` `}` |
| `COMMA`, `COLON`, `SEMICOLON` | `,`, `:` and `;` |

Because keywords, effects and types are taken, they can't be used as variable names. That includes some short words you might reach for, like `a`, `an`, `the`, `to`, `item`, `message`, `user` and `second`.
