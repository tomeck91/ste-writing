# Installation instructions for LLM agents

Do these steps in sequence. Each step has a check. If a check fails, stop and tell the user the full error message.

The commands are for bash (macOS, Linux, Git Bash). For Windows PowerShell, use the second command of each pair.

## Rules for the agent

- Do not replace or delete a skill folder that exists. Refer to step 1.
- Do not download the PDF of the standard without the approval of the user.
- Do not publish the PDF, or the index that the script makes from it. They are copyright ASD.

## Step 1: Clone the repository

If the folder `~/.claude/skills/ste-writing` exists, do not clone. If it is a clone of this repository, run `git pull` in it. If it is not, ask the user what to do.

```bash
git clone https://github.com/tomeck91/ste-writing.git ~/.claude/skills/ste-writing
```

```powershell
git clone https://github.com/tomeck91/ste-writing.git "$env:USERPROFILE\.claude\skills\ste-writing"
```

The repository is private. If git shows "Repository not found" or an authentication error, tell the user to get access from the owner and to run `gh auth login`.

If your agent is not Claude Code, use the skills folder of your agent in all the commands.

**Check:** the file `~/.claude/skills/ste-writing/SKILL.md` exists.

The writing rules are now available. Steps 2 to 4 are necessary only for the check script.

## Step 2: Find the PDF of the standard

The script reads the dictionary from the PDF of ASD-STE100 Issue 9. Look for it in this sequence:

1. A PDF file in the skill folder
2. A path that the user gives you. Ask the user for it.

If the user does not have the PDF, tell the user to download it free of charge from https://www.asd-ste100.org. If the user does not want the PDF, go to step 5.

**Check:** the PDF exists at the path.

## Step 3: Install the PDF library

The script was tested with Python 3.11. On Windows, use `python`, also in Git Bash, because `python3` can open the Microsoft Store. On other systems, use `python` if `python3` is not available. Use the same command in all the steps.

```bash
python3 -m pip install pymupdf
```

```powershell
python -m pip install pymupdf
```

**Check:** the command `python3 -c "import pymupdf"` (Windows: `python -c "import pymupdf"`) shows no error.

## Step 4: Make the dictionary index

Replace `PDF_PATH` with the path from step 2. Put `--pdf` before `build`.

```bash
python3 ~/.claude/skills/ste-writing/scripts/ste.py --pdf "PDF_PATH" build
```

```powershell
python "$env:USERPROFILE\.claude\skills\ste-writing\scripts\ste.py" --pdf "PDF_PATH" build
```

**Check:** the output starts with `877 approved, 1317 not approved`. If the numbers are very different, the PDF is possibly a different issue of the standard.

The index is in `~/.cache/ste100/`. The script does not use the PDF again.

Then examine one word:

```bash
python3 ~/.claude/skills/ste-writing/scripts/ste.py lookup ensure
```

```powershell
python "$env:USERPROFILE\.claude\skills\ste-writing\scripts\ste.py" lookup ensure
```

**Check:** the output is `ensure (v): NOT APPROVED, use: MAKE SURE (v)`.

## Step 5: Tell the user the result

Give the user this information:

- The folder that contains the skill
- The result of steps 2 to 4, or that you did not do them
- The next action: start a new session, then type `/ste-writing`.
