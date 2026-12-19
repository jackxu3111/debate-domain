# Debate Domain · 辩论领域

**Two agents argue. A judge picks a winner under rules you choose.**

Ask your coding assistant to debate a decision. Each side gets a separate context and the same evidence. The judge sets the scoring criteria before reading the arguments, then checks the claims against the original question.

让两个独立的智能体分别捍卫一个方案。裁判先定评分标准，再组织交叉质询。选「严格二选一」时，只要有可行选项，裁判就必须选出一个赢家。

## Try it / 快速上手

With Node.js and npm installed, run the [Skills CLI](https://skills.sh/docs) from your project and select your agent.

```sh
npx skills add jackxu3111/debate-domain
```

Alternatively, copy this directory into your agent’s skills folder as `debate-domain/`. Keep `SKILL.md`, `references/` and `scripts/` together. Start a new conversation if necessary.

安装后输入「领域辩论」，按提示选择辩题、裁决方式、赛制、运行环境和模型。也可以直接试试下面的指令。

> Use debate-domain. For a one-person app that must work offline, should I start with SQLite or a hosted database? Quick debate, strict A/B, answer in English.

> 展开辩论领域。明早吃鸡蛋灌饼还是小笼包？两家价格和等候时间一样。快速赛，严格二选一。

| Mode / 模式 | Decision rule / 裁决规则 |
| --- | --- |
| Strict · 严格二选一 | Pick A or B. No hybrid. 双方都违反硬约束时说明无可行选项。 |
| Optimize · 主方案优选 | Pick first, then allow removable improvements. 先定赢家，只吸收能解决具体缺陷的局部改进。 |
| Explore · 开放探索 | Test new options against the same rubric. 组合或第三方案也要证明收益超过成本。 |

## What changed the verdict? / 一场真实的早餐辩论

Both debaters gave the egg pancake a higher score for portion control because you can add toppings. The judge spotted the mismatch. Adding sauce changes flavor. A basket of soup dumplings lets you decide how many to eat.

两位辩手都把「能换配料」当成了「能调份量」。裁判把这一项判给了小笼包。鸡蛋灌饼仍以 **80.5 比 78** 胜出，因为拿取和收拾更方便。这是一次主观评分示例，换个权重就可能改变结果。

## Requirements and limits / 使用边界

- Tested with native Codex subagents and two CodeBuddy terminals via Orca. Orca is optional. Other hosts may need manual handoffs. Two separate contexts are required. A two-person match has no independent judge.
- Quick runs stop after two rounds or five minutes. Standard and deep runs allow up to five and eight rounds. These are dispatch limits. A host may continue work already in progress.
- The optional Python 3.9+ helper uses the standard library for local preferences and round state. The host runs the agents. See [runtime](references/runtime.md) and [round templates](references/templates.md).
- 多智能体会消耗各自的模型额度。使用外部模型前，请确认简报和往轮材料可以发送给对应服务。共享目录不提供权限隔离。比赛记录默认保存在项目的 `debate/` 下，请检查后再分享。
- Agent agreement is not independent verification. Check decisive claims before acting.

Feedback welcome via [GitHub Issues](https://github.com/jackxu3111/debate-domain/issues). Include the host, mode and a redacted example of what went wrong.
