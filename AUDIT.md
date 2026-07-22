# jc-xiachen-duanshipin-jiaoben 完成审计

审计日期：2026-07-21

设计依据：`/Users/by3/Documents/77777/docs/superpowers/specs/2026-07-21-jc-xiachen-duanshipin-jiaoben-design.md`

## 审计结论

标准 Skill 已创建在 `/Users/by3/Documents/77777/jc-xiachen-duanshipin-jiaoben`。本地范围内，目录、双模式路由、references、拍摄稿协议、确定性脚本、31 项自动测试和三项隔离上下文 forward 测试均通过。

部署验收尚未完全关闭：用户自有 APP 内的 Gemini 3.5 Flash 原生视频调用与项目文件持久化，以及一条未参与四样本规则提炼的新目标账号视频，当前无法在本地证明。用户已要求暂不分析剩余同账号视频，因此审计不以现有旧视频替代“未见新视频”门槛。

## 设计逐节审计

| 设计节 | 要求 | 实现证据 | 验证证据 | 状态 |
| --- | --- | --- | --- | --- |
| 1 | 一个 Skill，连续支持扒片与改编 | `SKILL.md` 路由 | `test_skill_contract.py` | 已通过 |
| 2 | 面向大众家庭伦理强情绪连续短剧，不复制整套 Wiki | `references/类型与目标受众.md`；8 个聚焦 reference | 目录清单与人工审阅 | 已通过 |
| 3 | 原生分析→结构指纹→母版→高保真改编 | `SKILL.md` 必做流程；`references/工作模式与输入输出.md` | 两份 forward raw 稿 | 已通过 |
| 4 | Gemini 原生视频优先；工具仅条件触发且局部复核 | `SKILL.md` 原生视频理解优先；`references/工具启动条件.md` | `工具路由.raw.txt`；媒体 CLI 实测 | 本地策略通过；APP 路由待外部验收 |
| 5 | 扒片直接输出完整母版；不确定关键事实不编造 | 工作模式、模板、风险边界 | `扒片模式.raw.txt` 通过验证器 | 合成原生观察通过 |
| 6 | 默认高保真改编，锁定结构指纹并处理冲突 | `references/高保真改编规则.md` | `改编模式.raw.txt`；结果对照 | 已通过 |
| 7 | 八个栏目；逐场完整执行字段；不生成隐蔽互动 | 最终拍摄稿模板与资产模板 | 契约测试、验证器测试、两份 forward 稿 | 已通过 |
| 8 | 普通手机可拍；自然真实；人物与空间连续 | 模板、结构金标准、反例边界 | 人物声明、空间路径、门未开直接进入回归测试 | 已通过 |
| 9 | 扒片服从原片；改编默认母版 ±15%；分场闭合 | `SKILL.md`；高保真改编规则 | 时长合计回归；420 秒与 240 秒 forward 稿 | 已通过 |
| 10 | 保存母版、结构指纹、改编要求和版本稿 | `SKILL.md`；工作模式 reference | 契约测试 | 协议通过；APP 实际写入待外部验收 |
| 11 | 标准目录、8 个 reference、2 个脚本、1 个资产 | 当前 Skill 目录 | 官方 `quick_validate.py` | 已通过 |
| 12 | 读取失败、歧义、冲突和校验失败时停止或纠正 | 工作模式、工具条件、风险边界、验证器 | 无效稿 CLI 返回 1；工具路由 forward | 已通过 |
| 13 | 先留无 Skill 基线，再做 forward 和多维验证 | `tests/baselines/`、`tests/forward/` | 3 个基线页、4 个 forward 页、结果对照、31 项自动测试 | 已通过 |
| 14 | 所有部署门槛同时满足 | 下方完成标准矩阵 | 本地证据与外部缺口清单 | 本地项通过；外部项待验收 |

## 完成标准矩阵

| 完成标准 | 权威证据 | 状态 |
| --- | --- | --- |
| 标准 Skill 目录校验通过 | 官方校验输出 `Skill is valid!` | 已通过 |
| 原生视频路径不默认调用备用工具 | 隔离上下文 `工具路由.raw.txt` 明确逐项不调用 | 本地行为通过；APP 待验收 |
| 明确要求工具时能正确调用 | `extract_video_evidence.py` 单测、真实 MOV 与 VP8/MKV 实测 | 本地 CLI 通过；APP 调用待验收 |
| 扒片达到结构金标准的栏目与执行颗粒度 | fresh `扒片模式.raw.txt`，8 场、420 秒、验证器 `VALID` | 合成观察通过 |
| 改编保留结构指纹而非只换名字 | fresh `改编模式.raw.txt`，结构对照、7 场、240 秒、验证器 `VALID` | 已通过 |
| 校验器发现栏目结构、人物、空间、时长和格式错误 | `test_validate_shooting_script.py` 17 项测试 | 已通过 |
| reference 同时保留支持规律和反例 | `爆款结构组件库.md` 与 `反例与风险边界.md` | 已通过 |
| 至少一条未参与规则提炼的新目标账号视频 | 尚无可用新视频；不得拿已分析样本替代 | 待外部验收 |

## TDD 与 forward 证据

- Skill 契约：9 项。基线先暴露双模式、完整栏目、事实边界和持久化缺失；forward 进一步暴露证据状态升级和金标准字段缺口，成品测试通过。
- 拍摄稿验证器：17 项。先复现人物/空间未校验和 `不得不冒充真人` 绕过，再覆盖真实栏目标题/顺序/非空、分钟换算、显式回程、责任人占位、互动行为模式与安全否定、路径起点/跨级/路径外和门状态矛盾。
- 备用媒体工具：5 项。先复现 `.bin` 输出容器错误，再以受支持容器白名单使未知或无后缀输入落到 MKV。
- fresh forward：三个隔离上下文只读取 Skill 与各自任务，不读取基线诊断、旧 forward 输出、设计或审计；三份 `.raw.txt` 未事后补字段。证据状态 RED 稿单独保存在 `tests/forward/evidence/`。

## 最新验证证据

```text
python3 -m unittest discover -s tests -p 'test_*.py'
结果：31 tests，全部通过

python3 -m py_compile scripts/*.py tests/test_*.py
结果：退出码 0

python3 /Users/by3/.codex/skills/.system/skill-creator/scripts/quick_validate.py <Skill目录>
结果：Skill is valid!

python3 scripts/validate_shooting_script.py tests/fixtures/valid_script.md
python3 scripts/validate_shooting_script.py tests/forward/扒片模式.raw.txt
python3 scripts/validate_shooting_script.py tests/forward/改编模式.raw.txt
结果：三份均为 VALID

python3 scripts/validate_shooting_script.py tests/fixtures/invalid_script.md
结果：退出码 1，并报告栏目、人物/空间声明、时长、逐场字段、待确认项和虚假互动错误
```

媒体实测：对 `756ddba071b7fb18388bd33003de6056.mov` 成功读取 H.264/AAC 元数据并生成定点片段/帧 dry-run；对真实 VP8 内容的 `.bin` 输入成功输出可读取的 `clip.mkv`。

Gemini Agent Skill 运行时兼容性实测：本机 Gemini CLI `0.51.0` 使用 `gemini skills link <Skill目录> --scope workspace --consent` 成功链接并发现 `jc-xiachen-duanshipin-jiaoben`。在受信临时工作区加入 `/Users/by3/Documents/77777` 为可读目录后，真实模型调用成功激活 Skill；输出明确默认不调用 FFmpeg、ffprobe、拆帧、音频提取、OCR 或 Whisper，并准确列出 6 类备用触发条件。运行统计显示只调用 `read_file` 2 次，媒体工具调用为 0，文件增删为 0。结构化证据保存在 `tests/runtime/gemini-cli-routing.json`。该证据证明标准 Agent Skill 可被 Gemini CLI 加载和执行，不等于用户自有 APP 或 Gemini 3.5 Flash 已完成集成验收。

交付文件扫描（排除 `tests/` 与本审计说明）未发现 `TODO/TBD/PLACEHOLDER`；这些词仅在占位符回归测试中出现。本地 Markdown 链接全部解析。互动违规词只存在于禁止规则、验证器模式、反例 fixture 和回归断言中。

独立复审逐轮复现并修正栏目结构、时长单位、显式回程、责任人占位、互动行为模式、金标准字段和证据目录问题；最终复审结论为本地交付无 Critical/Important 发现，批准本地成品。确定性互动门禁只覆盖常见显式模式，仍由 Skill 在语义层执行完整禁区审查。

## 外部验收步骤

1. 在用户 APP 加载本 Skill；若 APP 采用工作区 Skill 链接，确保 Skill 源目录也在模型可读目录内。向 Gemini 3.5 Flash 上传一条未参与规则提炼的新目标账号视频。
2. 只说“扒成能直接拍的剧本”，确认没有默认启动 FFmpeg/Whisper，并生成 `母版拍摄稿.md` 与 `结构指纹.md`。
3. 提出跨人物/场景改编要求，确认生成 `改编要求.md` 与递增版本稿。
4. 主动要求精确字幕或局部工具复核，确认备用工具只处理指定问题或时间段。
5. 用验证器验收两份成稿，将新样本结果加入 Wiki 后关闭部署门槛。
