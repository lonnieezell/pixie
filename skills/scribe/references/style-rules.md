# Style rules

How scribe pages are written. `scripts/lint_docs.py` checks the rules marked **(lint)**. The review pass checks the rest.

## Contents

1. Precedence
2. The reader
3. Voice and person
4. Sentences, paragraphs and words
5. Terms and the glossary
6. Procedures (steps)
7. UI labels
8. Warnings and destructive actions
9. Headings, lists and links
10. Images and media
11. Words of obligation
12. Sources

## 1. Precedence

When two rules disagree, the higher one wins:

1. **The project.** Its glossary and the UI-strings inventory. If the app says **Snapshots**, the docs say **Snapshots**, even where a style guide would prefer another word.
2. **This file and [ai-tells.md](ai-tells.md).**
3. **Microsoft Writing Style Guide**, then **Google developer documentation style guide** (procedures).
4. **GOV.UK content design guidance.**

Mailchimp's content style guide informs the voice sections. Diátaxis informs page types (see the templates). NN/g's research on how people read on screens is the reason for front-loading and short paragraphs.

## 2. The reader

Writers and creative people: novelists, screenwriters, academics, journalists, game masters. They're smart, articulate and often expert users of complex tools. They aren't technical. They think in manuscripts, chapters, scenes, drafts, characters and deadlines, not files, objects or data structures.

They usually arrive mid-task, often frustrated, sometimes frightened ("where did my chapter go?"). Many read English as a second language. People scan before they read (NN/g), so the first words of every page, heading and paragraph carry the most weight.

Complex topics such as sync, backup, export formats, Markdown, revision tracking, MIDI and audio, and permissions are not avoided or watered down. They're explained well: an analogy first, then the precise version, then where the analogy stops working.

## 3. Voice and person

- Write to "you", in active voice. Use passive only when the actor genuinely doesn't matter ("Backups are kept for 30 days").
- Sound like a patient, experienced user explaining the app to a writer friend: warm, direct, specific, honest about rough edges. Clarity beats personality. Docs are not marketing.
- Match tone to the reader's likely state. Friendly on getting-started pages. Calm and steady on recovery and troubleshooting pages: no exclamation marks, no jokes, no blame.
- Say plainly when something is confusing, slow or has a gotcha, and what to do about it. "Compare only works on scenes, not on whole chapters. To compare a chapter, take a snapshot of each scene in it."
- Use examples from writers' real work: a 90,000-word draft, chapter 12 that needs to move before chapter 9, a beta reader's comments, a grant deadline. Not "Document 1" or "foo".
- Say it once, briefly. Readers arrive mid-task and stop reading as soon as they have what they need, so every sentence must earn its place. **(lint, advisory)** Rough ceilings: how-to 400 words, troubleshooting 700, concept 900, tutorial 1,200. Background and rare cases go on their own pages, linked.
- Let rhythm follow the content. A short sentence after a long one is fine. Not every section needs three bullets, and not every page needs every optional section.

## 4. Sentences, paragraphs and words

- **(lint)** Sentences of 25 words or fewer. Paragraphs of 5 sentences or fewer.
- **(advisory)** Flesch-Kincaid grade 8 or lower. Concept pages may reach 9 or 10, but only because of defined terms. The formulas only count sentence and word length, so treat a miss as a prompt to look again, not a verdict.
- **(lint, warning)** Short, common words: "buy" not "purchase", "use" not "utilize", "help" not "assist", "start" not "commence", "before" not "prior to", "to" not "in order to".
- Use the reader's domain words: "Split your manuscript into scenes", not "Create child documents in the hierarchy". "Your project", not "the database". If the app's own label is technical, use the label, and explain it in the reader's words.
- No idioms or culture-specific references ("out of the box", "a home run", "low-hanging fruit"). They don't translate, and machine translation mangles them.
- Positive contractions are fine and sound human: "you'll", "it's", "you're".

## 5. Terms and the glossary

- Name the specialist term, explain it on first use, and link it to the glossary. Don't avoid "sync conflict", "quantize" or "front matter"; define them. A reader who learns the real word can search for it, ask about it, and understand the app's own messages.
- **(lint)** The first use of each glossary term on a page is a link (to the glossary entry or its concept page). The page that defines the term is exempt.
- One name per feature, everywhere. If the app calls it **Snapshots** in the Inspector and "Versions" in a menu, the docs pick the name the reader will see while doing the task, mention the other once ("the **Versions** menu shows the same snapshots"), and the audit reports the drift.

## 6. Procedures (steps)

- Numbered list, one action per step. **(lint)** Each step starts with an imperative verb, after an optional location or condition.
- Location before action: "In the **Inspector**, select **Notes**." The reader's eyes go to the place first.
- Condition before instruction: "If the **Sync Conflict** window opens, select **Keep Both**." Otherwise readers act before they reach the "if".
- Prefix optional steps with `Optional:`.
- Include the final OK, **Save** or **Export…** step. Readers stop at the last numbered step, and a missing "Save" loses their work.
- State the visible result after key steps, in the same step: "Select **Take Snapshot**. The snapshot appears at the top of the list with today's date." This is how the reader knows it worked.
- **(lint)** No more than 7 steps. Split longer procedures into sub-tasks with their own headings.
- **(lint)** No essays in steps. One action plus its result. If a step needs explaining, give a one-line "why" and link to the concept page.
- **(lint)** Never "simply", "easy", "just", "quick", "obviously" or "please" in steps. They tell a struggling reader the problem is them.
- **(lint, warning)** Input-neutral verbs: "select", "choose", "open", "turn on", not "click" or "tap", where more than one input method is possible. In a mouse-and-keyboard desktop app, "click" is what readers expect; set `desktop` in the config and lint with `--desktop`.
- Keyboard shortcuts go after the menu path, never instead of it: "Choose **Project** > **Take Snapshot** (Command-5)."

## 7. UI labels

- UI labels in bold, exactly as the user sees them: same spelling, same capitalization. **(lint)** Every bold phrase must match the UI-strings inventory. Bold is for labels, not emphasis.
- Leave off a trailing ellipsis in running text only when the inventory has the label without one too. Otherwise copy it: **Export…**.
- Menu paths: **Project** > **Export Manuscript…**. Bold each part.
- If you can't find a label in the code or the inventory, ask. Never invent one. Invented labels are the most common failure in generated docs, and a reader hunting for a button that doesn't exist blames themselves.
- Labels the operating system supplies (**Save**, **OK**, **Open** in a system file dialog) go in the inventory's `extra` list once confirmed.

## 8. Warnings and destructive actions

- **(lint)** In warnings, errors and destructive actions (delete, empty, replace, overwrite, roll back), write "cannot" and "do not" in full. Readers skim past "n't", and here a missed "not" loses work.
- Say what will be lost and whether it can be recovered, before the step that does it. Put the warning before the step, not after.
- Calm and neutral. No capital-letter shouting, no "IMPORTANT!!!". The fact itself is serious enough.
- On data-loss pages, start with what's safe: "Your text is almost certainly still there. Inkwell keeps both versions when a sync conflict happens."

## 9. Headings, lists and links

- **(lint)** One H1 per page (or none if the site generator renders the front-matter title as the H1). No skipped levels.
- **(lint)** Sentence-case headings, no end punctuation (FAQ questions excepted), no colon subtitles ("Exporting: A complete guide").
- Headings say what the section helps with, in the reader's words: "Get a deleted scene back", not "Trash management".
- **(lint)** A complete lead-in sentence before every list. Make it carry information ("On the Mac that has your latest changes:"), not filler ("Follow these steps:"). A list of plain links under **Related**, **Next steps** or **What you can do with…** needs none: the heading is the lead-in.
- Use bullets for genuinely parallel items. If the items need "because" or "but" between them, write a sentence or two of prose instead.
- **(lint)** Descriptive link text: the target page's title or what it helps with. Never "click here", "here", "this link" or "read more".
- **(lint)** No directional references ("see above", "the table below") or colour-only references ("the green button"). Link to the section, or name the control. Screen-position words ("top-right") get a warning: name the area instead (**Inspector**, **Binder**, toolbar), since layouts change with window size and right-to-left languages.

## 10. Images and media

- Screenshots tightly cropped around the action, so the reader can match them to their own screen.
- **(lint)** Every image has alt text that says what the reader should notice, not "screenshot".
- Images supplement steps, never replace them. Every instruction must work for someone who can't see the image.
- No video-only instructions. A video can accompany a page; it can't be the page.
- When you can't take a screenshot, leave an image reference with full alt text and the path where it should go, and list it in the report for a human to capture.

## 11. Words of obligation

- "Must" for real requirements: "Your Mac must run macOS 14 or later."
- "Need" for process steps: "You need to be signed in to iCloud first."
- "Can" for options: "You can change the separator."
- **(lint)** Never "you may be able to", "may potentially", "could possibly". If it depends, say on what.

## 12. Sources

- GOV.UK content design and style guide: https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/
- Mailchimp Content Style Guide: https://styleguide.mailchimp.com/
- Microsoft Writing Style Guide: https://learn.microsoft.com/en-us/style-guide/welcome/
- Google developer documentation style guide, procedures: https://developers.google.com/style/procedures
- Diátaxis: https://diataxis.fr/
- Ableton Live manual, the concept-first model: https://www.ableton.com/en/manual/welcome-to-live/
- NN/g, "How Users Read on the Web": https://www.nngroup.com/articles/website-reading/
