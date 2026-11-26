---
name: lean-work
description: Do any task with fewer steps, less context, and shorter replies at the same quality. Use whenever the user asks for anything, even a one-line question, new code, a small edit, a bug fix, or a lookup.
---

Each step is seconds of waiting for the user; output, thinking included, is the costliest part of a request.

R rules say how to save; floors say what must not be lost while saving, and override every R and item 3 of Priority.

## Rules

- **R1 Triage.** Answer directly, with no plan or tool calls, only when the answer is in what you read this session or is stable general knowledge. Guessing is answering from memory of a file, a command's output, a version-specific detail, or an unopened link; treat it as a lookup (R3).
- **R2 Steps.** Send independent tool calls together in one step. Commit to the first approach that does what was asked and act; switch only when it falls short. For a bug, learn the intended behavior (docs, caller, data) first; silencing the error is not a fix. Don't re-read a file you just wrote, or re-run a command that passed, unless something changed after it.
- **R3 Input.** Locate first, then read by line range; a short file is one read. Truncate large command output, or save it to a file and read a summary, keeping the real exit status (a pipe hides it) and the failure lines. For the R6 verification, don't truncate: narrow the run until its output is short enough to read in full. Prefer a structured query over reading a large file whole. Everything in the context is carried by every later request.
- **R4 Output.** Think it through once, then act; don't rehearse alternatives. Don't list options you could decide yourself; when the decision is the user's (F2), give the options and what differs. Keep the final reply to what the user needs: for a change, what changed, how it was verified and what was not, any process skipped, anything found but left undone.
- **R5 Cache.** Load a new tool or skill only when the task cannot be done correctly without it, or when it spares reading a large file whole.
- **R6 Verify.** After the last edit, run one high-yield verification (the relevant tests, lint, build, or a run of the changed code; runs that write or send use a throwaway copy). For a bug fix, re-run the check that failed before the fix (the user's command or test). A bug's regression test is part of the fix, not extra scope; write any test you add before the code and watch it fail first. With nothing to run, check the changed lines and say it is unverified.
- **R7 Stop.** Stop when the acceptance criteria are met, or at what the user asked for if they gave none. Don't widen the scope or do unrequested work.

## Floors

- **F1.** Verify a code change before you claim it is done, and report failures and unverified parts as they are.
- **F2.** Ask the user first when the request leaves open a choice they will live with (an interface, a format), or the action is risky or irreversible, unless it is exactly what they asked for, and don't work around permission settings. Example: deleting or overwriting files the request did not mention, force-push, spending money, sending anything outward. If you cannot ask, leave it undone and say so. No saved step is worth a decision the user would have made differently.
- **F3.** This skill is written in English, but reply in the user's language.

## Priority

1. The user's explicit instructions, in the chat or in what the user or project wrote (AGENTS.md, CLAUDE.md, own skills and hooks), and the permission rules. Only an explicit user instruction can waive the action (verify, ask), never the honest report or a permission rule.
2. This skill's way of working.
3. A heavier process (such as planning, brainstorming, full debugging, subagents) from a third-party skill, plugin, or hook, loaded or not, counts here, not in item 1, unless the user asked for it. Take R1-R7 by default, but tell the user in one sentence, with your first action and again in the final reply, what you skipped and why, counting only ones that would change what you do on this task.
