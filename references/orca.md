# Orca 外部编排

仅在已选用 Orca 且工具可用时使用。先加载宿主的 orchestration 技能并核对实际命令。下列是分段示例，逐段检查结果，勿整段运行。仅示范 CodeBuddy 双辩手，先确认两种型号均支持 --effort，传入已核实的安全标识符，不能直接拼接用户输入。不同模型分别配置，其他 CLI 按宿主指引启动。Spec 放临时目录。

把[回合模板](templates.md)的交稿指令直接复制到双方首轮 Spec 和每次后续 send 正文，独立终端不一定读过技能。简单题补充「请通过 worker_done 直接返回完整中文稿，主持代存。无需运行命令或读写文件。」需要文件交稿时才指定各自独占路径和本轮阅读范围。若仍触发计数审批，不代批、不放宽权限，取消计数后直接收稿。

两个 CodeBuddy 同时冷启动曾发生锁竞争，先等 T1 就绪再创建 T2。未就绪先排查，勿继续。复用终端派发省略 --worktree。worker-start 返回只表明已派发，验收须检查双稿。DeepSeek 429 时仅可使用用户已批准且可用的备用（例如 flash 对应的 sg 通道），记录实际切换，否则等待预算内重试或报告。禁止修改全局设置或跳过权限检查。

正常结束、超时及异常均按宿主指引停止本场 worker、关闭本场创建的终端，核实释放，保留用户原有终端。第 4 段仅收官时执行。

```sh
ORCA="${ORCA_CLI_COMMAND:?填入已解析的 CLI 路径}"
: "${PRO_MODEL:?}" "${PRO_EFFORT:?}" "${CON_MODEL:?}" "${CON_EFFORT:?}"

# 1. 建 Run
RUN_ID=$("$ORCA" orchestration run-create --environment local --objective "<辩论主题>" --json \
  | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["runId"])')

# 2. 错峰启动两个 CodeBuddy 终端（逐个等 tui-idle，防启动锁竞争卡死）
T1=$("$ORCA" terminal create --environment local --worktree current \
  --title "Debate-正方" --command "codebuddy --model $PRO_MODEL --effort $PRO_EFFORT" \
  --keep-open --json | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["terminal"]["handle"])')
"$ORCA" terminal wait --environment local --terminal "$T1" --for tui-idle --timeout-ms 45000 --json >/dev/null

T2=$("$ORCA" terminal create --environment local --worktree current \
  --title "Debate-反方" --command "codebuddy --model $CON_MODEL --effort $CON_EFFORT" \
  --keep-open --json | python3 -c 'import sys,json; print(json.load(sys.stdin)["result"]["terminal"]["handle"])')
"$ORCA" terminal wait --environment local --terminal "$T2" --for tui-idle --timeout-ms 45000 --json >/dev/null

# 3. 并行派发回合（注意：传 --terminal 时省略 --worktree）
d=$(mktemp -d)
"$ORCA" orchestration worker-start --environment local --run "$RUN_ID" \
  --spec-file "$SPEC_PRO" --terminal "$T1" --keep-open --task-title "R1-正方" \
  --json >"$d/pro.out" 2>"$d/pro.err" & p1=$!
"$ORCA" orchestration worker-start --environment local --run "$RUN_ID" \
  --spec-file "$SPEC_CON" --terminal "$T2" --keep-open --task-title "R1-反方" \
  --json >"$d/con.out" 2>"$d/con.err" & p2=$!
wait "$p1" || echo "check pro.err"
wait "$p2" || echo "check con.err"

# 4. 赛后清理（全部回合落盘且报告完成后务必执行）
"$ORCA" terminal close --environment local --terminal "$T1" --json || true
"$ORCA" terminal close --environment local --terminal "$T2" --json || true
```

---
