# lean-work

[中文说明](./README.md)

A ZCode skill that makes GLM Coding work faster and cost fewer credits. Once loaded, the model works differently: fewer steps, less context read, shorter thinking and replies, with the quality floor held.

## The problem it addresses

A common experience with GLM-5.4: the result is good, but it takes long and burns credits.

Time and credits mostly go to two things (rough estimates from my own machine; yours will differ):

- Every extra step (one model request) costs at least another ten-odd seconds of waiting.
- Output (thinking included) is priced about 15 times higher than cache-hit input.

So the lever is fewer steps and less needless thinking, not less research. This skill changes neither the model nor the reasoning level, only the part the model controls.

## What it makes the model do

| Situation | Rule |
|---|---|
| Simple question | If the answer is in what you already read this session, or is stable general knowledge, answer directly. No plan, no tools. |
| Getting work done | Send independent tool calls in one step. Commit to the first approach that does what was asked; switch only when it falls short. For a bug, learn the intended behavior first. Silencing the error is not a fix. Don't re-read a file you just wrote, or re-run a command that passed. |
| Reading | Locate first, then read by line range. Truncate large command output, or save it to a file and read a summary, keeping the real exit status and the failure lines. |
| Replying | Think it through once, then act. Don't rehearse alternatives or list options you could decide yourself. The final reply says what changed, how it was verified, and what was not. |
| Loading tools and skills | Load a new one only when the task cannot be done correctly without it. |
| Verifying | After the last edit, run one focused verification (the relevant tests, lint, build). For a bug fix, re-run the check that failed before the fix and add a regression test. |
| Stopping | Stop when the acceptance criteria are met. Don't widen the scope or do unrequested work. |

**Three floors no rule can override:**

- Never claim a code change is done before verifying it. Report failures and unverified parts as they are.
- Ask the user first when the choice is theirs to live with, or the action is risky or irreversible. Never work around permission settings.
- The skill is written in English, but replies follow the user's language.

**How it relates to other process skills:** the user's explicit instructions and permission rules come first, then this skill. When a third-party skill or hook demands a heavier process (planning first, brainstorming, a full debugging workflow, subagents), the lean rules apply by default, and the model tells the user in one sentence what it skipped and why. Prefer the opposite? Edit the Priority section in `SKILL.md`.

## Install

Requires ZCode with skill support.

Available in every project:

```bash
git clone https://github.com/0505ttt/lean-work.git
mkdir -p ~/.agents/skills
cp -R lean-work/.agents/skills/lean-work ~/.agents/skills/
```

For one project only: copy `.agents/skills/lean-work/` into that project's root.

Once installed, just ask for what you need and it triggers from its description. To force it, put `/skill lean-work` before the task.

## Measured results

**Small sample; not a conclusion.** I ran one debugging task once with and once without the skill, on ZCode 4.0.0 with GLM-5.4 at the default reasoning level: fix an out-of-range error in a vocabulary-review script and add a test. Group A had no skill loaded. Group B was force-loaded with `/skill lean-work`.

| | A: without | B: with lean-work |
|---|---|---|
| Steps (model requests) | 12 | 11 |
| Credits (list price) | 298.9 | 193.6 |
| Model time | 450 s | 357 s |
| Output tokens (thinking included) | 35,163 | 20,221 |
| Automated acceptance | passed | passed |
| Other skills loaded along the way | 3 | 0 |

- Credits are list price, computed with BigModel's public coefficients. What you are actually charged depends on the time of day.
- Automated acceptance checked three things: the existing tests still pass; a regression test was added that fails on the unfixed code; the command that used to error no longer does.
- Group A followed the installed superpowers workflow (systematic debugging, TDD, verification before completion). Group B said so and skipped it.
- **There was no blind grading**, so "same quality" currently rests on automated acceptance alone. The other task types (explaining a concept, research with sources, refactoring) have no paired data.

These numbers show that one run came out cheaper. They do not show the skill works. Try it on your own tasks and compare.

## Known issues

- **It can stall under permission modes that need approval.** The "save large output to a file" rule makes the model write logs to a temp directory. In ZCode's build mode that needs a manual approval, and the session waits.
- **It points the opposite way from workflow-enforcing plugins.** For example, the superpowers hook requires calling a skill whenever one might apply, brainstorming first, and writing a failing test first. Which side wins is unsettled. The Priority section is my call, and you can change it.
- **Two things are out of reach:** the session's reasoning level, and the fixed per-request overhead (tool definitions, the skill list, and so on). Cutting that means trimming plugins and skills.
- Tested only on ZCode with GLM-5.4. Other skill-capable tools should work in principle, but are untested.

## License

[MIT](./LICENSE)
