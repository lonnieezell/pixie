# AI-writing tells

Patterns that make a page read as machine-written. Readers who spot them stop trusting the page, and most of them also make the text longer and vaguer. `lint_docs.py` catches the vocabulary, filler, hedges, contrasts, em dashes and heading problems. The review pass catches the rest (marked **review**).

The fix is almost never a synonym. Ask what the sentence is actually claiming, then say that plainly, with a specific detail.

## Contents

1. Vocabulary
2. Filler transitions and signposting
3. Constructions
4. Punctuation and formatting
5. Tone
6. Sameness

## 1. Vocabulary

| Word or phrase | Before | After |
|---|---|---|
| delve | Let's delve into snapshots. | A snapshot is a saved copy of one scene. |
| seamless(ly) | Sync works seamlessly across devices. | Changes you make on your Mac show up on your iPad within a minute or so, when both are online. |
| robust | Inkwell has a robust backup system. | Inkwell keeps the last five backups of each project, and you can change that number. |
| leverage | Leverage labels to track progress. | Use labels to see which chapters still need work. |
| unlock | Unlock the power of Markdown export. | Export to Markdown when you want to edit your book in another app. |
| elevate | Elevate your writing workflow. | (Delete. Say what the feature does.) |
| empower | Comments empower collaboration. | Your editor can leave comments on any scene, and you see them in the **Inspector**. |
| streamline | Streamline your revision process. | Mark each scene **Revised Draft** as you finish it, so you can see what's left. |
| effortless(ly) | Effortlessly reorganize chapters. | Drag a chapter in the **Binder** to move it. Its scenes move with it. |
| harness | Harness the Inspector. | Use the **Inspector** to keep notes next to the scene they belong to. |
| embark, journey | Embark on your writing journey. | Start your first project. (A "hero's journey" in a story is fine.) |
| tapestry, realm, landscape | The rich landscape of export options. | Inkwell exports to four formats. ("Landscape orientation" is fine.) |
| game-changer, cutting-edge | A game-changing snapshot feature. | Snapshots let you try a big rewrite and go back if it doesn't work. |
| navigate the complexities | Navigate the complexities of sync. | Sync has one tricky case: editing the same scene on two devices while offline. |
| a testament to | The trash is a testament to Inkwell's care for your work. | Deleted scenes stay in the **Trash** until you empty it. |
| plays a crucial/pivotal role | Labels play a crucial role in organization. | Labels let you colour-code scenes, for example by point-of-view character. |
| in today's fast-paced world | In today's fast-paced world, backups matter. | (Delete. Start with the fact.) |
| when it comes to | When it comes to exporting, Inkwell offers options. | Inkwell exports to EPUB, Word, PDF and Markdown. |
| rest assured | Rest assured, your work is safe. | Your text is still on this Mac. Here's how to find it. |

## 2. Filler transitions and signposting

| Pattern | Before | After |
|---|---|---|
| Additionally / Furthermore / Moreover | Additionally, you can add comments. | You can also add comments. (Or just start the sentence.) |
| It's worth noting that / Importantly / Notably | It's worth noting that snapshots aren't synced. | Snapshots stay on the device where you took them. |
| Let's dive in / Let's explore | Let's dive into the Binder. | The **Binder** shows every part, chapter and scene in your project. |
| In this guide we will | In this guide, we'll cover export. | (Delete. The title says it.) |
| In summary / In conclusion / Ultimately / Overall | In summary, snapshots protect your work. | (Delete the summary paragraph. See section 3.) |

## 3. Constructions

| Pattern | Before | After |
|---|---|---|
| "Not just X, it's Y" / "not X, but Y" | It's not just a backup, it's peace of mind. | Backups are full copies of your project, saved every time you close it. |
| "Whether you're an X or a Y" opener | Whether you're a novelist or a screenwriter, export matters. | Export your manuscript when it's ready to send to an agent, an editor or a store. |
| Reflexive groups of three **(review)** | Fast, flexible and powerful. | (Keep only the claim you can back with a detail.) |
| Rhetorical-question openers **(lint, warning)** | Ever lost a chapter? | If a chapter is missing from the **Binder**, check the **Trash** first. |
| One-line punchline closing a paragraph **(review)** | ...and that's it. Your book is ready. | (Delete the punchline. Say what to check instead: "Open the file in Apple Books to check the chapter breaks.") |
| Summary paragraph restating the page **(review)** | In short, snapshots let you save, compare and roll back. | (Delete. End on the last useful thing, usually a link to the next task.) |

## 4. Punctuation and formatting

| Pattern | Before | After |
|---|---|---|
| Em dashes **(lint: more than one per page)** | Snapshots — saved copies of a scene — live in the Inspector. | Snapshots are saved copies of a scene. You find them in the **Inspector**. |
| Colon-subtitle headings **(lint)** | Exporting: A Complete Guide | Export your manuscript |
| Title Case headings **(lint)** | Recover A Deleted Scene | Recover a deleted scene |
| Emoji in headings or bullets **(lint)** | ✨ New features | New features |
| Bold for emphasis **(lint: bold must be a UI label)** | This is **really** important. | Write the consequence instead: "This deletes the scene permanently." |
| Bullets where prose reads better **(review)** | Three one-word bullets: "Fast", "Safe", "Simple". | One sentence that says what happens and why it matters. |

## 5. Tone

| Pattern | Before | After |
|---|---|---|
| Hype and cheerleading **(lint: exclamation marks, "happy writing")** | You're all set! Happy writing! | Your project is ready. Next, [import your existing draft](import-a-draft.md). |
| Praising the feature **(lint)** | This powerful feature... | (Say what it does.) |
| Apologizing **(lint)** | We're sorry for the inconvenience. | (State the fix.) |
| Hedging stacks **(lint)** | This may potentially help resolve the issue. | This fixes most sync conflicts. If it doesn't, try the next cause. |
| Addressing a question nobody asked **(lint)** | Great question! | (Delete.) |

## 6. Sameness

**(review, plus a lint warning when most paragraphs open with the same word.)**

Machine-written pages have a shape: every section the same length, every list three items, every paragraph opening "You can..." or "This...". Real explanations are uneven, because some things need more words than others. A section that needs one sentence gets one sentence. A section about the risky part gets more.
