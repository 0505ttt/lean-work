[← Overview](../README.en.md)　·　[Live results (中文) ↗](https://lean-work-3ojc.zai.site/)　·　[简体中文](./cases.md)

# Selected case studies

Same task, same machine and the same GLM-5.4 reasoning setting. One session ran GLM-5.4 directly. The other enabled lean-work. All paired figures follow the order **GLM-5.4 → GLM-5.4 + lean-work**.

<a id="pagination"></a>

## Engineering · Why did the same ticket appear twice?

[Explore the two pages ↗](https://lean-work-3ojc.zai.site/#case-api)

A support team needs a list of open tickets, two per page. The API sliced the list before filtering and used too small an offset. We ran the old and repaired implementations on the same six tickets.

| Ticket list | Page 1 | Page 2 | Reported total |
|:--|:--|:--|--:|
| Before repair | **#102** | **#102**, #103 | 6 |
| After repair | #102, #103 | #105, #106 | 4 |

**The two repaired copies of `tickets.py` were byte-for-byte identical.** Both filtered before paginating. Both passed 840 pagination checks and six parameter checks prepared separately. Four tests added by the session with lean-work failed on the original code and passed after the fix.

**First run · 14,973 → 8,735 output tokens, 329.8 → 167.5 seconds of model time.** Estimated credits fell from 97.8 to 44.3.

We ran both test suites against a reference implementation with 16 separate faults, introduced one at a time. The baseline caught 13 and the session with lean-work caught 14. The extra catch was a response reporting a page size of 20 when the caller requested 2.

<details>
<summary>What happened when we reversed the order?</summary>

We ran the session with lean-work first and the baseline last. Both passed the independent checks. The baseline used 28,406 output tokens and 478.0 seconds. The session with lean-work used 20,733 and 322.4 seconds. These new test suites detected 16 and 12 faults respectively. Across both rounds, the session with lean-work used **32.1% fewer output tokens and 39.4% less model time**. The additional fault caught above refers to the first run.

</details>

<a id="incident"></a>

## Operations · Find an incident in 19,059 log lines

[Inspect the failure timeline ↗](https://lean-work-3ojc.zai.site/#case-log)

The task covered production traffic from 10:00 up to, but excluding, 10:15. Both sessions removed duplicates and health checks and found 7,220 business requests, including 245 failures.

- The export endpoint accounted for 175 failures. Of those, 159 came from release r43.
- Failures peaked at 10:06. Between 10:06 and 10:12 inclusive, 163 export requests failed.
- An on-call engineer could start with the r43 changes and application logs. Confirming the cause would require evidence from the service.

**First run · 38,565 → 26,226 output tokens, 609.5 → 343.7 seconds.** Estimated credits fell from 165.3 to 91.6.

<a id="orders"></a>

## Reconciliation · Which of 15,575 rows represent paid orders?

Keeping the highest revision per order and removing duplicates left 6,000 orders. Of those, 3,619 were paid. With the field names `count` and `cents` specified, both sessions matched the independent counts and amounts across all four regions. The total was 146,378,402 cents.

**Follow-up with explicit fields · 21,754 → 5,857 output tokens, 345.7 → 74.2 seconds.** The prompts below include an example of that schema.

<a id="excel"></a>

## Office work · Did the last correction make it into Excel?

[Check all seven rows ↗](https://lean-work-3ojc.zai.site/#case-minutes)

A meeting covered 12 items. At the end, the chair reassigned the exhibit labels from Gu Xin to Xu Shu and changed the due date to Friday. We reopened the workbook and checked the headers and seven outstanding tasks against the meeting notes, cell by cell.

| Task | Owner | Due date | To confirm |
|:--|:--|:--|:--|
| Proofread exhibit labels | Xu Shu | 2026-12-25 | None |
| Reprint booklets |  | 2026-12-25 | Owner |
| Map the accessible route | Chi Lang |  | Due date |
| Prepare Q&A cards |  |  | Owner and due date |

**First run · 57,228 → 25,648 output tokens, 1,049.4 → 398.4 seconds.** Across this run and the reverse-order repeat, the session with lean-work used 45.4% fewer output tokens and 50.9% less model time. The repeat includes a failed request that took 103.6 seconds and recorded no token usage.

This is a translated excerpt from the workbook for the simulated meeting. All three sessions applied the final corrections, left unknown fields blank, froze the first row and enabled filtering. The baseline session also investigated a font rendering issue. Subsequent sessions could draw on local tool information from that work.

## Documentation · Which limits changed?

The task used a fictional product called Paper Ferry. We supplied its manual, archive and 3.3 release notes. A new Studio export of 58,000 rows needs two TSV files at the updated 30,000-row limit or three JSONL files at the unchanged 24,000-row limit. Both sessions found the five-job concurrency limit, 48-hour resume window and the exception for archived exports.

We checked the numbers against the cited files and verified that the current export rules were kept separate from the archived limits.

<a id="cli"></a>

## Development · Adding and refactoring CLI commands

Both versions of the lookup command support case-insensitive substring matches on the word field. Both return the expected hint and exit code for a miss, and leave the data intact. **First run · 20,910 → 9,996 output tokens, 468.2 → 164.3 seconds.**

For a separate refactor, both sessions started from the original code, split four commands into handlers and preserved the CLI behavior. All 12 original tests passed. **26,894 → 18,691 output tokens, 412.6 → 246.8 seconds.**

## Programming · Sold-out events and refunds on a later date

**JavaScript booking form.** We ran the function from the session with lean-work with the same initial selection of four tickets for the 10:00 show in East City. Each row below changes the available inventory independently. The function passed 972 additional input checks and preserved the source data.

| Available inventory | Returned show | Tickets | Booking |
|:--|:--|--:|:--|
| Morning tickets available | East City 10:00 | 4 | Enabled |
| Morning sold out, two left in the afternoon | East City 14:00 | 2 | Enabled |
| East City sold out | West Bank 15:20 | 4 | Enabled |
| Everything sold out | Empty | 0 | Disabled |

**Daily store report.** A store collected 3,000 cents on December 20 and refunded 2,500 cents on December 22. The SQLite query from the session with lean-work applied the refund on the 22nd. With no new payments that day, the store showed net sales of −2,500 cents. A second store with no transactions still appeared. The query passed all 100 dataset and date checks.

[Explore the saved outputs for each input (Chinese)](https://lean-work-3ojc.zai.site/#choose) or [save the page](./playground.html) and open it locally.

## Earlier test · Where did the missing day go?

The programs behind the original screenshot both fixed the array bounds error. We checked those saved programs against the rounding rule in the project's README. For example, 25 days multiplied by 2.3 gives 57.5 days, which rounds to 58. From November 26, 2026, the baseline scheduled January 22, 2027. The session with lean-work scheduled the correct date, January 23.

We combined 359 intervals, 45 difficulty factors and four grades. The interval and due date matched the rule for 64,518 baseline inputs and **all 64,620 inputs** with the session with lean-work. This additional local check used the original programs and left the original model usage figures unchanged.

## Try these prompts

Substitute your own filenames. Specify field names and types when the next step depends on a machine-readable result.

```text
/skill lean-work Reconcile orders.csv. Keep the latest revision per order ID, remove duplicates and include only paid orders. Write result.json with one object per region. Use integer fields count for the number of orders and cents for the total in cents. Verify every region and the grand total.
```

```text
/skill lean-work Turn meeting.md into actions.xlsx for tomorrow's stand-up. Apply the final corrections to owners and dates. Leave unknowns blank and flag them for follow-up. Exclude completed, cancelled and deferred tasks. Freeze the header, enable filtering and reopen the workbook to verify it.
```

## Which part used fewer tokens?

The table separates the final request from the preceding requests in the first round. The earlier calls used tools. The final call ended the reply. Figures show GLM-5.4 → GLM-5.4 + lean-work.

| Task | Output before the last request | Output in the last request |
|:--|--:|--:|
| Minutes to Excel | 56,554 → 24,975 | 674 → 673 |
| Pagination fix | 13,566 → 7,041 | 1,407 → 1,694 |

**The Excel task saved 31,580 output tokens, including 31,579 before the final request.** Pagination used 287 more output tokens in the last request, yet saved 6,238 overall. Most of the savings in these examples occurred while reading, working and checking. Output combines reasoning, text and tool arguments. The records do not give a reliable separate measure of reasoning tokens.

[Usage by request](../examples/recorded/usage.csv) · [Replay the saved files](../examples/README.md#run-the-comparison)

<a id="method"></a>

## Method

<details>
<summary>Setup, totals and automated checks</summary>

On December 22, 2026, we ran eight initial tasks, repeated four with the order reversed and added JavaScript and SQL tasks. Each configuration used one fresh session per task and batch. The totals below include all 14 pairs in that series. We checked the earlier ZCode 4.0.0 test separately.

| Totals | GLM-5.4 | GLM-5.4 + lean-work |
|:--|--:|--:|
| Output tokens | 395,443 | 269,568 |
| Model time | 6,568.5 s | 4,147.5 s |
| Full turns | 6,678.9 s | 4,186.8 s |
| Input + output | 10,668,568 | 4,166,525 |
| Est. credits | 2,073.9 | 1,085.5 |
| Checks passed | 14 / 14 | 13 / 14 |

Across this series, the session with lean-work used **31.8% fewer output tokens and 36.9% less model time**. Full turn durations, including tool overhead, fell **37.3%**. These totals sum individual sessions, some of which ran concurrently. Total tokens include repeated context and cached input. Longer tasks contribute more to the totals.

**Which check failed?** Both sessions returned the correct amounts in the first reconciliation task. The original prompt left the regional value type open. The validator expected named fields and the session with lean-work used arrays. Both passed after the follow-up prompt specified those field names.

- ZCode 4.2.1 ran GLM-5.4 at its highest reasoning setting on the same machine. Each session started with its own copy of the same example code or synthetic business data. Prompts matched except for sample paths and the explicit Skill prefix.
- The baseline had no lean-work installed. We invoked the other versions with `/skill lean-work` and checked which version each session loaded. Other installed Skills remained available.
- Time is the sum of model request durations for the main task. It excludes separate tool execution and human waiting time. Output includes reasoning tokens. We calculate percentage changes before rounding.
- We used the same estimate as the earlier test. For 10,000 tokens, the weights are 4.6 credits for uncached input, 1.1 for cached input and 16 for output. Billing can differ.
- Sampling, workflow, cache state, service load and project memory can affect the results. To evaluate your own workflow, agree on acceptance checks first and repeat the tasks in reverse order using fresh sessions.

</details>

<details>
<summary>Four additional tasks and totals for all 18 comparisons</summary>

Each row compares GLM-5.4 → GLM-5.4 + lean-work. We verified 8,288 inventory inputs and 957 selection inputs. Expense checks covered the department totals and 425 over-limit claims. The release check distinguished a failure, a cancellation, a job still running and one missing result.

| Task | Output tokens | Model time (s) | Checks |
|:--|--:|--:|:--|
| Stock reservation | 33,246 → 23,619 | 444.7 → 268.4 | Both passed |
| Travel claims | 18,795 → 31,872 | 307.1 → 466.6 | Both passed |
| Release decision | 44,478 → 30,358 | 551.4 → 571.3 | Both passed |
| Cross-page selection | 51,345 → 38,656 | 689.2 → 647.5 | Both passed |

Across all 18 pairs, output changed from 543,307 to 394,073 tokens (27.5% less), and model time from 8,560.9 to 6,101.3 seconds (28.7% less). Automated checks passed in 18 and 17 sessions respectively. The release decision with lean-work includes 61.8 seconds of waiting for a failed request with no token usage recorded. The overview highlights selected cases. These totals include every pair from both batches.

</details>

[Installation](../README.en.md#install)　·　[Read the Skill](../.agents/skills/lean-work/SKILL.md)
