# AI-writing tells

Patterns that make a page read as machine-written. Readers who spot them stop trusting the page, and most of them also make the text longer and vaguer. `lint_docs.py` catches the vocabulary, filler, hedges, contrasts, em dashes and heading problems. The review pass catches the rest (marked **review**).

The fix is almost never a synonym. Ask what the sentence is actually claiming, then say that plainly, with a specific detail. If it claims nothing, delete it.

## Vocabulary and filler (lint)

The linter flags hype and stock words (delve, seamless, robust, leverage, unlock, elevate, empower, streamline, effortless, harness, journey, landscape, "plays a crucial role", "when it comes to", "rest assured"), sentence-opening filler (Additionally, Moreover, Importantly, Ultimately, In summary) and signposting ("Let's dive in", "It's worth noting", "In this guide we will"). Real uses such as "landscape orientation" and "hero's journey" pass.

| Before | After |
|---|---|
| Sync works seamlessly across devices. | Changes you make on your Mac show up on your iPad within a minute or so, when both are online. |
| Inkwell has a robust backup system. | Inkwell keeps the last five backups of each project, and you can change that number. |
| Streamline your revision process. | Mark each scene **Revised Draft** as you finish it, so you can see what's left. |
| Navigate the complexities of sync. | Sync has one tricky case: editing the same scene on two devices while offline. |
| Rest assured, your work is safe. | Your text is still on this Mac. Here's how to find it. |
| It's worth noting that snapshots aren't synced. | Snapshots stay on the device where you took them. |

## Constructions

| Pattern | Before | After |
|---|---|---|
| "Not just X, it's Y" **(lint)** | It's not just a backup, it's peace of mind. | Backups are full copies of your project, saved every time you close it. |
| "Whether you're an X or a Y" opener **(lint)** | Whether you're a novelist or a screenwriter, export matters. | Export your manuscript when it's ready to send to an agent, an editor or a store. |
| Rhetorical-question openers **(lint, warning)** | Ever lost a chapter? | If a chapter is missing from the **Binder**, check the **Trash** first. |
| Reflexive groups of three **(review)** | Fast, flexible and powerful. | (Keep only the claim you can back with a detail.) |
| One-line punchline closing a paragraph **(review)** | ...and that's it. Your book is ready. | Open the file in Apple Books to check the chapter breaks. |
| Summary paragraph restating the page **(review)** | In short, snapshots let you save, compare and roll back. | (Delete. End on the last useful thing, usually a link to the next task.) |
| Bullets where prose reads better **(review)** | Three one-word bullets: "Fast", "Safe", "Simple". | One sentence that says what happens and why it matters. |
| Em dashes **(lint: more than one per page)** | Snapshots — saved copies of a scene — live in the Inspector. | Snapshots are saved copies of a scene. You find them in the **Inspector**. |

## Tone (lint)

No cheerleading ("You're all set! Happy writing!"), praise for the feature ("This powerful feature..."), apologies ("We're sorry for the inconvenience") or emoji. Say what the feature does, or state the fix. Hedging stacks get the same treatment: "This may potentially help resolve the issue" becomes "This fixes most sync conflicts. If it doesn't, try the next cause."

## Sameness

**(review, plus a lint warning when most paragraphs open with the same word.)**

Machine-written pages have a shape: every section the same length, every list three items, every paragraph opening "You can..." or "This...". Real explanations are uneven, because some things need more words than others. A section that needs one sentence gets one sentence. A section about the risky part gets more.
