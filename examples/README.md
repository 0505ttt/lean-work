# 在自己的 ZCode 里跑同一道题

[首页](../README.md) · [结果与方法](../docs/cases.md) · [六组原值](./selected.csv) · [English](#run-the-comparison)

从项目根目录运行。用 Python 3.10 或更新版本。工单题还需要本地已有 pytest。准备和检查都在本地完成，只有在 ZCode 提交任务才会调用模型。

<a id="proof"></a>

## 直接核对两轮交付

只想看原来的程序和工作簿有没有做对，可以跳过 ZCode。下列命令不会调用模型。工单检查会把保存的代码和测试复制到临时目录运行，请先确认你信任这些文件。

```bash
python3 examples/proof.py --numbers
python3 examples/proof.py
python3 examples/proof.py --full
```

- 第一条从[逐次用量](./recorded/usage.csv)重算两轮合计。A 直接使用 GLM-5.4，B 在同一模型上启用 lean-work。制表复测的一次异常等待已计时，该行没有 token 用量记录。
- 第二条核对下表中的 4 个工作簿和 4 份接口修复，再把首轮相同的接口副本改成固定返回每页 20 条。直接使用模型时写的测试仍通过，启用 lean-work 后写的测试能发现问题。
- 第三条再用[同一份参考程序和 16 种错误](./recorded/faults.py)，分别重跑两轮的测试。首轮未启用和启用 lean-work 时分别检出 13 和 14 种，换序后为 16 和 12 种。

| 任务 | 先直接使用 GLM-5.4 | 先启用 lean-work |
|:--|:--|:--|
| 工单分页 | [未启用](./recorded/api-38/) · [启用](./recorded/api-52/) | [未启用](./recorded/api-71/) · [启用](./recorded/api-64/) |
| 纪要转 Excel | [未启用](./recorded/minutes-58/actions.xlsx) · [启用](./recorded/minutes-33/actions.xlsx) | [未启用](./recorded/minutes-91/actions.xlsx) · [启用](./recorded/minutes-21/actions.xlsx) |

工单文件保留原文，附加 `.txt` 后缀，避免不同组的同名测试一起运行。原始材料用模拟数据，复测时请在下面的独立目录里开始。

<a id="repeat"></a>

## 1　先选一个案例

| 任务 | 要查什么 | 需要的环境 |
|:--|:--|:--|
| [工单分页](./cases/api/brief.md) | 840 组分页输入、6 组无效参数、原有测试和新增回归测试 | Python、pytest |
| [订单对账](./cases/report/orders.csv) | 15,575 行模拟订单的最新修订、四区金额、笔数和字段 | Python 标准库 |
| [纪要转 Excel](./cases/minutes/brief.md) | 7 项待办、空缺信息、最终更正、冻结表头和筛选 | 检查只需 Python 标准库 |
| [网关排障](./cases/incident/brief.md) | 19,059 行模拟日志、接口与版本统计、交接报告的关键数据 | Python 标准库 |

例如，准备工单题的两个副本。

```bash
python3 examples/verify.py prepare api ../lean-work-tickets
```

其他三题各用一个新目录，选择你需要的命令。

```bash
python3 examples/verify.py prepare report ../lean-work-orders
python3 examples/verify.py prepare minutes ../lean-work-excel
python3 examples/verify.py prepare incident ../lean-work-logs
```

目标必须是仓库外的新目录。已经存在的文件不会被覆盖。

## 2　用相同的模型和档位做对照

用 ZCode **分别打开**新目录里的两个子目录。各开一个新会话，在里面提交上一级对应 txt 文件里的原文。不要直接打开包含两组的父目录。

- `baseline` 读 `baseline.txt`。这个项目不带 lean-work。若全局已经装过同名 Skill，请用未加载该 Skill 的环境做对照。
- `with-lean-work` 读 `with-lean-work.txt`。项目已放入 lean-work，提示词以 `/skill lean-work` 开头。确认实际加载了本项目的文件。

两份提示词只差调用前缀。保留两边各自的输出 token 和主任务模型用时。执行次序、缓存和环境也会影响用量。复测时换一个全新的目录，交换两组的执行顺序。

## 3　核对交付

工单题会复制并运行模型交付的 Python 程序和测试。先检查交付代码，只运行你信任的版本。对账题用本地 SQLite 从原始数据复算。

```bash
python3 examples/verify.py check ../lean-work-tickets
python3 examples/verify.py check ../lean-work-orders
python3 examples/verify.py check ../lean-work-excel
python3 examples/verify.py check ../lean-work-logs
```

只需运行所选题目对应的命令。工单题要求保留旧测试，新增用例要在旧程序上失败、在修复后通过。对账题要求每个地区都使用整数 `count` 和 `cents`，这次使用的是明确字段名的题目。制表题重新打开工作簿逐格核对。排障题核验统计文件与报告关键数据，原因分析和建议仍需要人读。

直接运行 `python3 examples/verify.py` 可以用 [selected.csv](./selected.csv) 重算首页降幅。这份表保存已测案例的输入、输出和毫秒数，不读取本机账号或聊天记录。

## Run the comparison

To check the saved outputs without a model call, run `python3 examples/proof.py --numbers` for usage, or `python3 examples/proof.py` for the four workbooks, four pagination fixes and the page-size fault. Add `--full` to run all 16 faults against both sets of tests from each round. Review the saved Python files before executing them. They use a `.txt` suffix on disk to prevent accidental test discovery. The runner copies them into temporary folders before running pytest.

From the repository root, use the commands above with Python 3.10 or later. The ticket case also needs pytest. The order, Excel and log checks use the standard library. Preparation creates a new directory outside this repository and two independent project copies.

Open `baseline` and `with-lean-work` as separate ZCode projects. Start a fresh session for each and paste the corresponding text from the parent directory. Use identical model settings. Make sure the baseline has no global lean-work and check that the other session loads the project copy. Repeat in reverse order in new folders if needed.

Run the matching `check` command to verify the outputs. Inspect generated Python code before running it. Ticket checks execute the solution and its tests in a temporary copy. The order check recomputes totals from the original CSV. The local helper never calls a model or reads your account. Running it with no arguments recalculates the published percentages from the saved examples.
