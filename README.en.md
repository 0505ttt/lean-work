# ![lean-work · Fewer tokens. Faster delivery.](./docs/assets/lean-work-en.png)

<p align="center">
  <strong><a href="https://github.com/0505ttt/lean-work/raw/refs/heads/main/lean-work.zip">Download&nbsp;↓</a></strong> ·
  <a href="#install">Install</a> ·
  <a href="https://lean-work-3ojc.zai.site/">Results&nbsp;↗</a> ·
  <a href="./README.md">中文</a>
</p>

**lean-work is a single-file Skill for ZCode.** It guides GLM-5.4 to gather related inputs together, avoid repeated work and verify the result before handing it over. Keep your existing model and reasoning settings.

## 162 seconds saved

A support agent filtered for pending tickets and saw the same ticket on two consecutive pages. We gave GLM-5.4 the same code and asked it to fix pagination and add regression tests. Both sessions used the highest reasoning setting.

<picture>
  <source media="(max-width: 650px)" srcset="./docs/assets/pagination-en-mobile.png">
  <img width="100%" src="./docs/assets/pagination-en.png" alt="Ticket pagination on GLM-5.4, with and without lean-work. Output tokens dropped from 14,973 to 8,735 (41.7%). Model time dropped from 329.8 to 167.5 seconds (49.2%).">
</picture>

**The two fixes were identical and passed all 846 independent checks.** In the first round, the tests written with lean-work caught one more fault. The caller requested two tickets per page, but the API reported a page size of 20.

<details>
<summary>First-round figures and regression test coverage</summary>

| First run | GLM-5.4 | GLM-5.4 + lean-work |
|:--|--:|--:|
| Output tokens | 14,973 | **8,735** |
| Model time | 329.8 s | **167.5 s** |
| Faults caught | 13 | **14** |

The repaired `tickets.py` files matched byte for byte. The regression tests differed. We introduced 16 faults into a correct reference implementation, one at a time, and ran each test suite against every fault.

[Compare both rounds](./docs/cases.en.md#pagination) · [Check the files yourself](./examples/README.md#run-the-comparison)

</details>

<a id="install"></a>

## Get started in ZCode

1. **[Download lean-work.zip](https://github.com/0505ttt/lean-work/raw/refs/heads/main/lean-work.zip)** and extract it. Put the resulting `lean-work` folder under `.agents/skills/` at the root of your project. Create the directories if needed. Check that the file is at [`.agents/skills/lean-work/SKILL.md`](./.agents/skills/lean-work/SKILL.md).
2. **Start a new task** with `/skill lean-work`, a space and a description of what you need. Include a way to check the result. For a project with a ticket API, try this prompt.

```text
/skill lean-work After filtering for pending tickets, the same ticket appears on two consecutive pages. Fix pagination, keep the API unchanged and add a regression test that fails on the old code.
```

<details>
<summary>Try an office task</summary>

Put your meeting notes in the project and change the filename in the prompt to match.

```text
/skill lean-work Turn meeting.md into an Excel tracker named actions.xlsx. Apply the last correction to each owner and due date. Flag missing details for confirmation. Reopen the file to check every row.
```

[Meeting notes](./examples/cases/minutes/meeting.md) · [Check the rows (中文)](https://lean-work-3ojc.zai.site/#case-minutes) · [Download Excel](https://github.com/0505ttt/lean-work/raw/refs/heads/main/examples/recorded/minutes-33/actions.xlsx)

</details>

<details>
<summary>Use the same Skill across projects</summary>

Move the extracted `lean-work` folder to `~/.agents/skills/` for a user-wide installation. Choose either this approach or the project installation. Preserve any local edits when updating.

If you cloned this repository, run the following command from its root. It leaves an existing installation in place.

```bash
if [ -e "$HOME/.agents/skills/lean-work" ]; then
  printf '%s\n' 'Found lean-work. Keeping your local version.'
else
  mkdir -p "$HOME/.agents/skills" &&
    cp -R .agents/skills/lean-work "$HOME/.agents/skills/"
fi
```

</details>

## What about reports, spreadsheets and debugging?

Both outputs passed the same checks in each example below. We selected cases where output tokens and model time both fell by at least 30%.

| Task and verified result | Output ↓ | Time ↓ |
|:--|--:|--:|
| **[Order totals](./docs/cases.en.md#orders)**<br>3,619 paid orders across four regions | **73.1%** | **78.5%** |
| **[Excel tracker](./docs/cases.en.md#excel)**<br>Seven tasks with the final owners | **55.2%** | **62.0%** |
| **[CLI search](./docs/cases.en.md#cli)**<br>Case-insensitive matches and unchanged input | **52.2%** | **64.9%** |
| **[Log analysis](./docs/cases.en.md#incident)**<br>175 failed exports in 19,059 log lines | **32.0%** | **43.6%** |
| **[CLI refactor](./docs/cases.en.md#cli)**<br>Four commands and 12 passing tests | **30.5%** | **40.2%** |

**Did the savings hold in reverse order?** We repeated the Excel and pagination tasks with the order reversed. Across both rounds, Excel used **45.4% fewer output tokens and 50.9% less model time**. Pagination used **32.1% fewer output tokens and 39.4% less model time**.

[Explore outputs (中文)](https://lean-work-3ojc.zai.site/#choose) · [See all comparisons](./docs/cases.en.md#method) · [Rerun four tasks](./examples/README.md#run-the-comparison)

<details>
<summary>Test setup and source data</summary>

We used synthetic inputs on one machine running ZCode 4.2.1 with GLM-5.4 at its highest reasoning setting. Order totals use the follow-up prompt with explicit field names. The other examples show the first round. Output tokens include reasoning. Model time sums request durations in the main task.

[Chart data](./examples/selected.csv) · [Usage by request](./examples/recorded/usage.csv) · [Saved outputs](./examples/recorded/) · [Method](./docs/cases.en.md#method)

</details>

## How it works

For large files, compute totals and flag exceptions with tools. For code, reproduce the failure, make the change and rerun the failing case. For a spreadsheet, reopen the workbook and check its contents. Reuse valid checks when the inputs have stayed the same.

User instructions, project rules and required approvals still apply. [Read the Skill](./.agents/skills/lean-work/SKILL.md) and adapt it to your team.

[Install](#install) · [中文](./README.md) · [MIT License](./LICENSE)
