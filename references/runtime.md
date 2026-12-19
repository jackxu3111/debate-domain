# 配置与运行

## 初始化一次，按平台复用

以下命令由主持执行。D 指向本技能目录内的 scripts/debate.py，使用绝对路径。HOST 取当前宿主稳定标识，如 codex、claude-code、antigravity、orca。Python 3.9+ 标准库即可。

```sh
python3 "$D" show "$HOST"
python3 "$D" setup "$HOST" --mode ask --participants 3 --preset standard --engine auto --judge current --pro auto --con auto
```

show 只读，未配置返回内置默认。单独 setup 不问辩题，按主文第 2–5 步分屏设置默认值，可选每场询问。仅用户要求初始化或持久修改时 setup，合并到对应 profile 后回读。平时只读，单场选择不写回。固定偏好用于预填。旧配置缺失的推理强度按 ask 处理。三个角色可分别用 --judge-effort、--pro-effort、--con-effort 保存宿主支持的强度。切换型号时重新选强度。

配置位于 XDG_CONFIG_HOME（默认 ~/.config，Windows 用 APPDATA）下的 debate-domain/config.json。无 Python 时用宿主文件能力读写同样 JSON，形如 {"version":1,"profiles":{"codex":{"mode":"ask","preset":"standard","participants":3,"engine":"auto","judge":"current","pro":"auto","con":"auto"}}}。不可持久化时明确说明。保留其他平台配置，损坏时不覆盖。只存偏好，严禁令牌、命令或用户辩题。配置值当数据处理，不拼接执行。

## 每场先探测，再选执行方式

- 分别检查宿主的原生子会话和外部编排能力。即使 native 可用也完成 Orca 检查。show orca 只读偏好，不能用于检测安装。记录宿主和执行路径两个独立字段。
- 查找 orca-cli、orchestration 技能和本地可执行文件。按 orca-cli 说明解析 CLI，优先 ORCA_CLI_COMMAND，开发环境用 orca-dev，Linux 非托管环境仅查 orca-ide，避免误启动同名屏幕阅读器。若有对应指南先读取。用该 CLI 的 status --json 检查运行状态，orchestration --help 核对 run-create 和 worker-start，核对所需 worker CLI。只读，不启动应用或付费任务。区分已安装、正在运行、支持编排与实际 worker 已验证。未能确认时说明原因，不声称未安装。
- 例如「本场在哪运行？」选「Codex 原生子智能体」或「Orca 编排（独立终端，可跨工具）」。已安装但未就绪则标明限制。不得静默切换路径。选 Orca 后读取 [Orca 操作](orca.md) 并按可用 CLI 分别核实模型。

## 模型选择与派发

1. 选好路径再枚举实际模型和各自支持的强度。Codex 优先用 list_agent_models 等宿主发现工具。没有枚举能力时请求用户输入可验证的型号或明确选择宿主默认。显示供应商/通道，跨服务要说明资料传输。不要凭名称推断额度、价格或账号权限。
2. 先弹出「本场使用哪套阵容？」列出具体型号与强度，含当前裁判及双方。可列双辩手低强度、已保存阵容、明确继承当前配置、逐角色自定义。省额度方案优先展示可用的轻量模型和低强度，不能保证费用。若未核实当前裁判型号或强度，标明未知。不得将 auto 标签当成具体型号。
3. 自定义时按裁判、正方、反方逐个选模型，再根据各自能力选强度；反方可选“与正方相同（显示具体值）”。两人制跳过裁判。若仅指定部分角色或只给型号，补问缺项。仅支持默认强度时明确展示。当前裁判不能原地切换时说明限制，只有用户选定可运行的独立裁判后才转交。
4. 启动前核对角色、模型、推理强度、渠道四项。原生派发把用户明确选定的型号和强度分别传给 model 与 reasoning_effort（或等价参数），适用时用 fork_turns=none。仅明确同意继承时才省略覆盖参数。外部 CLI 按工具支持映射。任一不支持就停在对应选项，不降级、不提强度、不静默替换。roster.md 分列请求值与实际返回值，未回显写未核实。续派沿用已确认阵容。

## 调度

仅执行用户已选路径，检查独立上下文和返回结果。

1. **native**。Codex 使用当前暴露的子智能体创建、等待和后续派题能力，支持时关闭历史继承。Claude Code 使用本机可用的 Agent 或子代理，Antigravity 使用其原生子会话。保持正反两个独立会话。不能续派则按简报、同方历史和已公开往轮重建对应角色。不同工作树无法共享时由主持转存回稿，不要求安装 Orca。
2. **orca**。已选择且具备外部编排权限时，读 [Orca 操作](orca.md)。不得擅自把项目资料传给外部服务。
3. **file**。独立对话共享同一绝对目录。主持给出两条加入指令，如「debate-domain join <场次绝对路径> pro」与 con。加入者只读 brief.md、state.json、往轮公开稿，按轮号提交，已交则等待。没有后台唤醒时明确半自动，让用户在对应会话说“继续”，不无限轮询。
4. **manual**。无共享目录时转发带场次、角色、轮号的任务包与回稿，核对配对。没有文件能力则在对话中保留简报、状态和完整报告。仅一个上下文时提供加入指令，等待真实对手。

两人制由正方兼任记录员，只做机械转交、状态更新及并列摘录，双方各自独立评分。使用简报预定量表，按双方逐维评分均值计算程序性推荐，明示“无独立裁判”。对硬约束或事实存在未核实分歧时披露双方依据，降低置信度。严禁虚构第三票。需要盲交的内容仅按协议隔离，共享文件夹不提供权限级保密。

## 场次与状态

每场选全新路径 RUN，如 <workspace>/debate/<topic-slug>-<unique-id>。使用现有文件系统工具或下列脚本，二者遵循同一协议。主持把准备好的简报放在临时文件 BRIEF，传入**合并后的实际参数**，示例如下。

```sh
python3 "$D" start "$RUN" --brief "$BRIEF" --mode strict --preset standard --participants 3
python3 "$D" status "$RUN"
```

只有主持（两人赛为记录员）写全局状态。start 创建简报副本及 round-01，state.json 保存 mode、preset、participants、round、max_rounds、deadline（Unix 秒）、status、completed（完整配对轮数）。记录实际模型及其他预算于场次单独的 roster.md，不给辩手展示。派发和等待前核对剩余预算，等待设上限。脚本只检查时限，不会唤醒会话或杀进程。

文件交稿由各方写入，直接回稿由主持分别代存。写入者先写当前 round-NN 下独占临时稿，完整后同目录原子改名 pro.md 或 con.md，禁止覆盖已有稿。status 的 missing 只判断非空，主持另验内容、场次及身份。验收后写纪要，每轮只选择以下一条执行一次，回读状态再派题。

```sh
python3 "$D" advance "$RUN"
python3 "$D" advance "$RUN" --question "具体能改变裁决的未决问题"
python3 "$D" advance "$RUN" --stop "证据已充分"
```

常规终轮默认显式 --stop，加赛才传 --question。预算耗尽、取消或失败亦用 --stop 并说明原因。closed 或 interrupted 禁止续派。缺稿不补造，内容验收失败须标注并排除该轮。重启时核对实际目录与状态，不覆盖旧场。无脚本时同样先完成双稿验收再原子更新状态。
