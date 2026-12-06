---
type: reference
status: active
updated: 2026-12-06
tags: [ste, style]
---

# STE-100 Style Guide (for this vault)

This vault uses rules from ASD-STE100 Simplified Technical English.
The aim: text that is clear, short and has only one meaning.

## 1. Words
1. Use simple, common words. Example: "use", not "utilize". "start", not "initiate".
2. Use one word for one meaning. Use the terms in [[Glossary]].
3. Do not use synonyms for a term.
4. Technical names (method names, FFmpeg options, file names) are permitted. Put them in `code` format.
5. Use a verb as a verb only. Example: "test the export", not "do the export testing".

## 2. Sentences
| Text type | Maximum words per sentence |
|---|---|
| Procedure (instruction) | 20 |
| Description | 25 |

1. Use the active voice. "FFmpeg writes the file", not "the file is written".
2. Use the present tense for descriptions.
3. Write one instruction in one sentence.
4. Start an instruction with a verb (imperative). "Open the file."
5. Use "make sure that" for a check.
6. Do not use contractions ("do not", not "don't").

## 3. Paragraphs
1. Write one topic in one paragraph.
2. Use a maximum of 6 sentences in a paragraph.
3. Put the most important information first.

## 4. Procedures
1. Use numbered steps.
2. Write one action in each step.
3. Put a WARNING, CAUTION or NOTE **before** the step it applies to.
4. Write the result of a check in the same step: "Make sure that X shows Y."

## 5. Safety notices (Obsidian callouts)
| Notice | Use | Callout |
|---|---|---|
| WARNING | Risk of data loss or a broken export | `> [!warning]` |
| CAUTION | Risk of a wrong result | `> [!caution]` |
| NOTE | Useful information | `> [!note]` |
| PROTECTED | Code that must not change without a request | `> [!danger]` |

## 6. Note format in this vault
1. Start each note with YAML front matter: `type`, `status`, `updated`, `tags`.
2. Use `[[wikilinks]]` to other notes.
3. Use tables for data. Use Mermaid for flows.
4. Use the templates in `Templates/`.
