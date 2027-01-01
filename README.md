# ste-writing

A Claude Code skill that writes and reviews technical text in Simplified Technical English (ASD-STE100 Issue 9), so that each sentence has one meaning.

This skill is unofficial. It is not connected with ASD or approved by ASD.

## Installation

1. Clone this repository into your skills folder:

   ```
   git clone https://github.com/tomeck91/ste-writing.git ~/.claude/skills/ste-writing
   ```

2. Start a new Claude Code session.
3. Type `/ste-writing`, or ask for text in STE.

## Dictionary setup

The writing rules operate without the dictionary. The check script (`scripts/ste.py`) must have the dictionary from the standard.

1. Download ASD-STE100 Issue 9 free of charge from https://www.asd-ste100.org.
2. Install the PDF library: `pip install pymupdf`
3. Set the environment variable `STE_PDF` to the path of the PDF.

The first check makes a dictionary index in `~/.cache/ste100/`.

## Copyright

ASD-STE100 is copyright ASD. The rules in `references/rules.md` are a short summary in different words.
