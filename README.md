# ste-writing

A Claude Code skill that writes and reviews technical text in Simplified Technical English (ASD-STE100 Issue 9), so that each sentence has one meaning.

This skill is unofficial. It is not connected with ASD or approved by ASD.

## Installation with an LLM agent

Give this text to your agent (for example, Claude Code):

```
Install the ste-writing skill from https://github.com/tomeck91/ste-writing.
Clone the repository into my skills folder, then read INSTALL.md in it and obey the steps.
```

**If you are an LLM agent:** obey the steps in [INSTALL.md](INSTALL.md).

## Manual installation

1. Clone this repository into your skills folder:

   ```
   git clone https://github.com/tomeck91/ste-writing.git ~/.claude/skills/ste-writing
   ```

2. Download ASD-STE100 Issue 9 free of charge from https://www.asd-ste100.org.
3. Install the PDF library: `pip install pymupdf`
4. Make the dictionary index:

   ```
   python ~/.claude/skills/ste-writing/scripts/ste.py --pdf "PDF_PATH" build
   ```

5. Start a new Claude Code session and type `/ste-writing`.

Steps 2 to 4 are optional:

| Function | Without the PDF | With the PDF |
|---|---|---|
| Writing rules | Yes | Yes |
| Check of the sentence rules | Yes | Yes |
| Check of the words, and `lookup` | No | Yes |

For strict STE, the PDF is necessary.

## License and copyright

This skill has the [MIT license](LICENSE).

The license is not applicable to the ASD-STE100 standard, which is copyright ASD. This repository does not contain the standard or its dictionary. The rules in `references/rules.md` are a short summary in different words.
