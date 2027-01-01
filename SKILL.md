---
name: ste-writing
description: Write or review technical text in Simplified Technical English (ASD-STE100 Issue 9), so that each sentence has one meaning. Use for "STE", "simplified English", "make this unambiguous", and for English READMEs, installation and troubleshooting steps, runbooks, error messages, warnings, and instructions for other agents. Not for chat replies, marketing text or code.
---

# STE writing

The reader does the task from your text and cannot ask you a question. Each sentence must have one possible meaning. Clarity is more important than length: a text in STE is frequently longer than the original.

## Select the level

- **Core** (default): the rules below, and approved words where they sound natural.
- **Strict**: only when the user asks for STE, ASD-STE100 or compliance. Obey all 53 rules in [references/rules.md](references/rules.md), and use the dictionary for each word that is not a technical noun or a technical verb.

Never tell the user that a text "is STE compliant". ASD does not certify texts, and the check script finds only some violations. Say which level you used and what the script found.

## Workflow

1. **Get the facts.** Read the source fully. List each condition, limit, value, negation and warning. These must all be in the result.
2. **Divide the text by type.** A *procedure* tells the reader to do something. A *description* gives information. Do not mix them in one sentence or in one list.
3. **Write** with the rules below.
4. **Run the check** on the file (or use `-` for stdin):
   ```bash
   python <skill-dir>/scripts/ste.py check FILE
   ```
   Correct each real violation. The script uses patterns, so it also reports correct text. Ignore those lines.
5. **Compare with your list from step 1.** If a fact is missing or its meaning changed, correct the text. A correct fact is more important than a rule.

If the source is ambiguous, do not select a meaning silently. Ask the user, or keep the original words and tell the user about the problem.

## Core rules

**Sentences**
- Procedure: maximum 20 words. Description: maximum 25 words. Maximum 6 sentences in a paragraph, with one topic.
- Write one instruction in each sentence. Use two only when the actions occur at the same time.
- Put the condition first, then a comma: "If the build fails, delete the cache."
- Put three or more items or conditions in a vertical list.
- Do not use semicolons or contractions.
- Do not remove articles, subjects or "that" to make a sentence shorter: "Make sure **that the** port is open."

**Verbs**
- Use the imperative for steps: "Stop the service", not "The service should be stopped".
- Use the active voice. In descriptions, the passive is permitted only when the agent is unknown.
- Use the simple present, past or future. Not "has completed" or "is running", but "is completed" or "operates".
- Use an "-ing" word only in a technical noun ("logging level", "Troubleshooting"). Not "before running", but "before you run".
- Use a verb for the action: "Install the package", not "Perform the installation of the package".

**Words**
- One item has one name in the full text. Do not use synonyms for variety: "config file" does not become "settings file".
- Maximum three words in a noun group. Divide longer groups with "of", "for" or "on", unless the group is an official name.
- If "it" or "this" can refer to two things, write the noun again.
- Do not use slang or Latin abbreviations. Write "for example", not "e.g.".
- Do not change code, commands, paths, UI labels or error messages, also when they break a rule.

**Warnings**
- Put the warning before the step that it applies to. Start with the command or the condition, then give the risk.
- WARNING: risk of injury or death. CAUTION: risk of damage to equipment. For software, use CAUTION for loss of data, and obey the style of the project if it has one.
- A note gives information only. If the reader must do something, write a step.

**Certainty** (an addition, not an STE rule)
- "Must" is an obligation, "can" is a possibility. Do not change one into the other.
- Keep the doubt that is in the source: "The cause is possibly X. This is not verified."

## Words that frequently cause problems

| Do not write | Write |
|---|---|
| ensure, verify, check that | make sure that |
| should, shall | must (obligation), or the imperative (step) |
| may, might | can, or "it is possible that" |
| need to, require | must, "is necessary" |
| allow, enable (someone to) | let |
| perform, carry out | do, or the accurate verb |
| provide | give, supply |
| utilize, via | use, through |
| however, therefore | but, thus |
| prior to, once (= after) | before, after |
| follow the instructions | obey the instructions |
| test the system (verb) | do a test of the system |

STE approves many words as one part of speech only. For example, "test", "check" and "damage" are nouns, not verbs. The script cannot find this error, so look for it yourself.

Terms of the subject field are permitted, although the dictionary does not have them or does not approve them. Nouns: "database", "backup", "token". Verbs: "click", "download", "install", "debug".

To examine a word:

```bash
python <skill-dir>/scripts/ste.py lookup ensure allow since
```

## Example

Before:
> This tool can be used to migrate your database and it's highly recommended that a backup is created prior to running it; otherwise data may be lost.

After:
> This tool migrates your database.
>
> CAUTION: Before you run the tool, make a backup of the database. Without a backup, you can lose data.

The source does not give the cause of the data loss. Thus, the result does not give one: "If the migration fails, ..." would be a new claim.

## Other languages

STE is a standard for English. For Hungarian or other languages, use only the rules about structure:

- Short sentences, with one instruction in each sentence
- The condition first
- One name for one item
- The warning before the step.

Do not use the dictionary or the script, because their word rules are for English.

## Script setup

`check` always examines the sentence rules, and it does not need the PDF for them. For the word check and for `lookup`, the script must have the dictionary. It reads the dictionary from the user's own PDF and keeps an index in `~/.cache/ste100/`.

If the output shows "WORDS: NOT CHECKED", continue with the rules and the word table in this skill, and tell the user that the words were not checked. For the strict level, tell the user that the dictionary is necessary, and give these steps:

1. Download ASD-STE100 Issue 9 free of charge from https://www.asd-ste100.org.
2. Install the PDF library: `pip install pymupdf`
3. Make the index: `python <skill-dir>/scripts/ste.py --pdf PATH build`

The dictionary is copyright ASD: do not copy it into this skill, a repository or a published page.
