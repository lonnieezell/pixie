# Review pass

The brief for the fresh-reader reviewer. Give it to a subagent that hasn't seen the drafting, the code or the conversation: its value comes from knowing only what a reader knows.

## What to send the subagent

- The path of one page (or a small set of pages that link to each other, such as a how-to and its concept page). Not the code, not the inventory, not your notes.
- The persona, adapted to the app: "You're a novelist in your first week with <App>. You write in it every day but you've never used Markdown, you don't know what sync does behind the scenes, and English is your second language." Change the details to fit the page: a screenwriter for a script feature, a game master for a campaign tool, someone who just lost a chapter for a recovery page.
- The four tests below, and the return format.
- The instruction not to edit the page.

## The four tests

1. **Fresh-reader test.** As the persona, try to do the task using only the page. List every point where you'd hesitate: a term you don't know, a step that assumes something you didn't do, a place where you can't tell what to select, a missing expected result, a step that could mean two things.
2. **Front-loading test.** From the title and first sentence alone: what does the page help with, and does it apply to me (my role, my device, my version)? If either is unclear, say so.
3. **Outcome test.** For each critical step, can the reader tell whether it worked? Name the steps where they can't.
4. **Voice test.** Read it aloud. Does it sound like a person who has used the app, or like a brochure or a chatbot? Quote every line that reads as AI-written or as marketing (see the patterns in ai-tells.md, especially groups of three, punchline endings, summary paragraphs, bullets that should be prose, every section the same shape). Quote lines that sound condescending, cheerful at a bad moment, or alarming on a recovery page.

## Return format

```
Page: <path>
Persona: <one line>
Front-loading: pass | fail: <why>
Confusing points:
  - "<quoted text>": <what's confusing and what the reader would need>
Missing results:
  - Step <n>: <what the reader can't verify>
Voice:
  - "<quoted line>": <why it reads as AI, brochure, or wrong tone>
Verdict: ready | needs changes
```

Quote the exact text for every point, so the writer can find and fix it. Don't suggest rewrites unless one is needed to explain the problem.
