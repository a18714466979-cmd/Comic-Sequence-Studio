---
name: english-dialogue-motion-comic-skill
description: Convert AI drama, motion-comic, or cinematic short-form scripts and approved continuity references into detailed shot breakdowns, continuity-locked asset plans, locked monochrome 16:9 line-art storyboard groups, high-resolution production assets, Chinese-field production notes, and validated ZIP delivery packages. Use when the user asks to 按漫剧自动故事板标准执行, 自动做故事板和资产, 拆详细分镜, 生成高清线稿故事板, 补充全集人物资产、规划或复用单组人物/道具/场景资产, 修正连续性, 整理分组交付包, or continue the established AI-video storyboard workflow.
---
# AI 漫剧故事板制片流程

版本：14.10.6。完整生产任务使用 Seedance 2.0（SD2）。

以批准剧本、资产身份和动作连续性为依据制作可独立使用的故事板组。遵守用户最新纠正；不要自由增加剧情、人物、对白、道具或动作。篇章事实保存在项目记录，不写死历史主角名单。

## TASK 任务范围

- 用户只要求文字审查、提示词、故事板、单图或首尾帧时，完成该项；不自动扩成全套资产或ZIP。完整SD2组才适用分组格数、九图、场景套图及整包校验。
- 整集（全集）资产分析或补充先走 W-REUSE 与 W-CHAR 的「整集人物母版」并按 P-QA 对应项核图。单组九图规划、单组资产包补充与组包交付才走「单组人物参考」。同时请求两项时先建齐母版，再从母版取各组所需。
- 完整自动流程持续完成到已验证的ZIP交付；批尾待制作文字按 W-GROUP 交接，不能称其故事板已完成。
- 原稿秒数与建议时码仅供剪辑估算，不用于分组或拉长动作；未经实测或用户明确批准，时长写“待剪辑”。
- 已授权完整流程内直接处理常规制作、保存和局部修复；既有必要批准参考缺失、版本不明，或出现需要用户决定的对白变更时，暂停相关内容并确认。
- 用户明确要求修改本Skill时，将通用纠正更新到唯一规则位置；项目专属事实留在对应项目文件。

## READ 必须读取的规则

详细规则只在下表所列文件维护；本文件负责执行入口。不要只读本文件就生图。

| 阶段 | 必读文件 | 规则职责 |
|---|---|---|
| 拆镜、分组、资产生成或修复前 | [workflow-standard.md](references/workflow-standard.md) | W-SHOT、W-GROUP、W-BUDGET、W-REUSE、W-CHAR、W-PROP、W-SCENE、W-VISUAL |
| 任何镜头、图像、首尾帧、提示词设计或修复前 | [production-continuity-gates.md](references/production-continuity-gates.md) | G-CAMERA、G-HANDOFF、G-FRAME、G-DIALOGUE、G-REPAIR；具体可见性限定泛化的全战场展示要求 |
| 创建目录、文件、标签、TXT前，以及交付前 | [package-template.md](references/package-template.md) | P-FILES、P-TXT、P-SD2、P-MAP、P-QA、P-ZIP；字段格式、逐格绑定与唯一完整验收表 |

## FLOW 执行顺序

1. 读取用户当前范围、批准源稿、当前对话参考、既有资产、上一组交接与最新纠正，建立来源清单。
2. 建立连续性库存：当前篇章主角和其他身份（统一记录于人物资产表）、地点、道具；服装、装备、伤势、灯光；在场/活跃/失能/离场/死亡/消耗/变形名册，以及实际位置、动作阶段和运动方向。保持完整画外名册，但图像提示词仅列实际入画者。
3. 按 W-SHOT 写详细分镜；逐镜执行叙事价值、景别/机位/情绪、空间合理性、对白推进与追击审计。按 G-CAMERA/G-HANDOFF 核对可见性、固定结构及动作起止，按 G-DIALOGUE 保全源对白。
4. 按 W-GROUP/W-BUDGET 的单张故事板与九图预算统筹相邻内容；英文实际发声对白在生图前按 W-GROUP 逐整句计词与预排。再按对白类别或纯打斗节奏确定格数，锁分组及进入/退出状态，再并排核对每对组间末格→首格。不得用换景别掩盖状态重置。
5. 稳定分镜后逐格反查人物、道具和真实场景身份；生成前填写 P-TXT 的“资产复用核对”，列批准原文件、处理动作、具体理由与预计生图调用预算。依 W-REUSE 直接复用可用原图，只处理缺项。
6. 先按 W-CHAR/W-PROP 整理人物与道具，按 W-SCENE 锁定场景身份和正式颜色依据，逐地点检查故事板是否缺全景，按该节补充正打；反打仅按实际空间需求交付。必要正反打可按预算同图，单列于逐格局部。复用匹配的批准原图。需生图的道具和 HUD 按本组最终图位直接生成同类合辑，逐区写明名称、状态和功能细节。
7. 按 W-VISUAL 制作整组单张16:9、每格16:9的黑白高清线稿故事板及彩色运动辅助标注。按稳定镜号在同一次生图提示词列全本页画格、格序、机位、入画者和表演，直接生成最终布局的整页。逐格验实图，有缺漏或不合格格时以原页为底只修目标格，保留通过格并复核前后镜。准确格号、标签和HUD文字后加。细拆后逐对检查实际景别与角度，并连同跨板末格→首格核对表演、视线和动作。故事板须符合源分镜。
8. 以已验收故事板为实际机位/构图依据，按 W-SCENE/P-MAP 复用、补缺或生成 N格=N块且每块16:9的details。先列映射，优先按最终交付图位一次生成一张彩色净板合辑，再逐块核图。保留合格区，只修不合格区域。故事板、净板和道具各按用途分图。
9. 按 P-TXT/P-SD2 写权威生产记录及独立模型提示词。先锁定 `@图` 上传顺序及实际文件名，再写组级约束和固定逐镜字段。核对镜号、净板局部、表演与反应、状态、入画数量、说话人和实际英文对白；审计内容留在生产记录。
10. 按 P-QA 将批准分镜、最终故事板与SD2逐镜对齐，再从故事板逐格反查实际交付资产，再按 P-QA 分别验收黑白故事板与彩色资产，记录实际像素尺寸及100%核图具体结果。缺项或错配必须修复；文件/字段检查通过不能代替画面合格。
11. 完整任务按 P-ZIP 原子构建ZIP，运行目录及ZIP校验、CRC、相对路径/数量/逐文件SHA-256核对，交付验证后的下载入口。失效附件用新验证交付替换，不把临时文件装包。

## CHECK 校验入口

在完成适用的 P-QA 人工验收后运行：

```bash
python3 scripts/validate_storyboard_package.py /absolute/path/to/delivery --zip /absolute/path/to/delivery.zip
```

沿用原严格包校验；仅检查历史包时显式使用 `--allow-legacy`。新稿的 `@图` 上传清单、组级顺序及逐镜局部引用按 P-QA 对照最终成品人工核对。局部请求按范围验收。

脚本验证60词上限、跨组片段与记录原文的对应、文件及文本关系，并在批准源文件可本地访问时核对直接复用字节；它不能证明人物身份、真实地点、反打几何、局部实际机位、图中槽位数量、可读性、接触解剖或动作可达性。不得声称它证明了这些事项。
