# ![lean-work · 少用 token，更快交付](./docs/assets/lean-work-zh.png)

<p align="center">
  <strong><a href="https://github.com/0505ttt/lean-work/raw/refs/heads/main/lean-work.zip">下载 Skill&nbsp;↓</a></strong> ·
  <a href="#install">安装</a> ·
  <a href="https://lean-work-3ojc.zai.site/">实测&nbsp;↗</a> ·
  <a href="./README.en.md">English</a>
</p>

**lean-work 是 ZCode 的轻量 Skill。** 它让 GLM-5.4 一次查齐相关资料，减少重复读写，完成后用测试或数据核对结果。只需一个 Markdown 文件，模型和思考档位照旧。

## 修好分页，模型少用 162 秒

筛选「待处理」后，第二页又出现了第一页的工单。我们让 GLM-5.4 在最高思考档下修复同一份代码，并补上回归测试。

<picture>
  <source media="(max-width: 650px)" srcset="./docs/assets/pagination-zh-mobile.png">
  <img width="100%" src="./docs/assets/pagination-zh.png" alt="修复工单分页。GLM-5.4 启用 lean-work 后，输出从 14,973 降至 8,735 token，减少 41.7%。模型用时从 329.8 秒降至 167.5 秒，减少 49.2%。">
</picture>

**两组修好的接口代码完全相同，都通过了 846 项独立检查。** 首轮里，启用 lean-work 后写的测试还多抓到一种错误。用户明明指定每页 2 条，接口却告诉前端每页有 20 条。

<details>
<summary>查看首轮数据和检错方法</summary>

| 首轮 | GLM-5.4 | GLM-5.4 + lean-work |
|:--|--:|--:|
| 输出 token | 14,973 | **8,735** |
| 模型耗时 | 329.8 秒 | **167.5 秒** |
| 检出错误 | 13 种 | **14 种** |

相同的是修复后的 `tickets.py`，另写的测试各有不同。在一份正确的实现里逐一引入 16 种错误，再运行两组测试，记录它们分别检出了哪些错误。

[两轮检错结果](./docs/cases.md#pagination) · [核对修复文件和测试](./examples/README.md#proof)

</details>

<a id="install"></a>

## 在 ZCode 里用起来

1. **[下载 lean-work.zip](https://github.com/0505ttt/lean-work/raw/refs/heads/main/lean-work.zip)**，解压后把 `lean-work` 文件夹放进项目的 `.agents/skills/`。如果目录不存在，先建好。最后确认能看到 [`.agents/skills/lean-work/SKILL.md`](./.agents/skills/lean-work/SKILL.md)。
2. **新建任务**，输入 `/skill lean-work`，空一格写下需求和验收条件。比如在工单项目里直接发这句。

```text
/skill lean-work 筛选待处理工单后，第二页又出现了第一页的工单。修好分页，保持接口不变，补一个在旧代码上会失败的回归测试。
```

<details>
<summary>办公任务怎么写？</summary>

把会议纪要放进项目，按实际文件名修改下面这句。

```text
/skill lean-work 把 meeting.md 整理成待办表 actions.xlsx。负责人和日期按最后一次更正填写，缺失的标为待确认。交付前重新打开文件，逐项核对。
```

[查看纪要](./examples/cases/minutes/meeting.md) · [在线核对待办](https://lean-work-3ojc.zai.site/#case-minutes) · [下载 Excel](https://github.com/0505ttt/lean-work/raw/refs/heads/main/examples/recorded/minutes-33/actions.xlsx)

</details>

<details>
<summary>在多个项目里共用同一个 Skill</summary>

把解压后的 `lean-work` 文件夹放到 `~/.agents/skills/`。项目安装和全局安装任选一种即可。若已安装过，请先保留自己的改动。

如果已经克隆了本仓库，也可以在仓库根目录执行下面的命令。它会保留已有的同名目录。

```bash
if [ -e "$HOME/.agents/skills/lean-work" ]; then
  printf '%s\n' '已有 lean-work，保留当前版本。'
else
  mkdir -p "$HOME/.agents/skills" &&
    cp -R .agents/skills/lean-work "$HOME/.agents/skills/"
fi
```

</details>

## 对账、制表、排障，分别省了多少？

以下案例中，两组都通过了相同的验收。启用 lean-work 后，输出 token 和模型用时均减少了至少 30%。

| 任务与验收结果 | 输出 ↓ | 用时 ↓ |
|:--|--:|--:|
| **[订单对账](./docs/cases.md#orders)**<br>核对四个地区的 3,619 笔实付订单 | **73.1%** | **78.5%** |
| **[纪要转 Excel](./docs/cases.md#excel)**<br>7 项待办，含临时改派的负责人 | **55.2%** | **62.0%** |
| **[新增查找命令](./docs/cases.md#cli)**<br>忽略大小写，原始数据不变 | **52.2%** | **64.9%** |
| **[网关排障](./docs/cases.md#incident)**<br>从 19,059 行日志查出 175 次导出失败 | **32.0%** | **43.6%** |
| **[命令行重构](./docs/cases.md#cli)**<br>保留 4 个子命令，12 个测试通过 | **30.5%** | **40.2%** |

**把先后顺序换过来，还能省吗？** 制表和分页都换序复测了。两轮合计，制表的输出少了 **45.4%**，模型用时少了 **50.9%**。分页的输出少了 **32.1%**，模型用时少了 **39.4%**。

[看实际交付](https://lean-work-3ojc.zai.site/#choose) · [查看全部对照](./docs/cases.md#method) · [用四道原题复测](./examples/README.md#repeat)

<details>
<summary>测试环境与数据来源</summary>

用同一台电脑上的 ZCode 4.2.1 和 GLM-5.4 最高档处理模拟业务材料。对账取写明字段名后的复测，其余展示首轮。输出 token 含思考，模型用时为主任务各次模型请求用时之和。

[图表原值](./examples/selected.csv) · [逐次用量](./examples/recorded/usage.csv) · [交付文件](./examples/recorded/) · [统计方法](./docs/cases.md#method)

</details>

## 它把时间省在哪儿？

读取大文件时，先用工具算出总数和异常项。修代码时，先复现，再修改，最后重跑失败用例。生成表格时，重新打开成品核对数据。输入没变、已经验证过的步骤，可以直接复用结果。

项目规则、用户要求和必要的审批始终保留。可以直接[阅读完整的 Skill](./.agents/skills/lean-work/SKILL.md)，按团队习惯调整。

[安装使用](#install) · [English](./README.en.md) · [MIT License](./LICENSE)
