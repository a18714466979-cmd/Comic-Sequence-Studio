# Seedance 2.0 中文对白漫剧 skill | Seedance 2.0 Chinese-dialogue Motion Comic Skill

[简体中文](#简体中文) · [English](#english) · [Skill v14.8.12](SKILL.md)

[下载 Seedance 2.0 中文对白漫剧 skill ZIP](../../../downloads/chinese-dialogue-motion-comic-skill.zip)

[Seedance 2.0 更新日志 / Changelog](https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/main/CHANGELOG.md)

## 简体中文

这个 Skill 适合把中文漫剧的大纲或剧本变成可审核的分镜、16:9 线稿故事板和字节跳动 Seedance 2.0 制作参考。教程提供两种用法。分步制作适合边做边审。一键制作适合剧情和人物设定已经明确的短段落。

### 在哪里用

- **ChatGPT Work** — 如果当前账号可用，在输入框用 `@` 选择「Seedance 2.0 中文对白漫剧 skill」，再贴大纲或剧本。生图阶段在支持生成和编辑图片的会话里进行。[ChatGPT Skills 说明](https://learn.chatgpt.com/docs/build-skills)
- **GitHub Copilot** — 在 VS Code 中打开本仓库，进入 Copilot 的 Agent 模式，提示它使用 `chinese-dialogue-motion-comic-skill`。可用于拆分镜、盘点资产、写生图提示词和审核已有文件。需要出图时，使用当前环境已接入的生图工具，或把对应分组和参考图交给可生图的 Work 会话。[Copilot Agent Skills 说明](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)
- **推荐模型** — 优先选 **GPT-6.2 Sol**，推理强度从**高**起步。对白较密、跨组连续性较复杂或一键制作时，有**极高**选项可优先试用。模型和强度选项以当前账号和客户端为准。[ChatGPT Work 模型](https://learn.chatgpt.com/docs/models) · [Copilot 支持的模型](https://docs.github.com/en/copilot/reference/ai-models/supported-models)

### 中英文对白版怎样选择（Seedance 2.0）

按成片的**实际对白语言**选择。使用这两个 Skill 制作视频时，每组在视频生成界面选择 **15 秒**。这是提交设置，不是剪辑时长或对白能否播完的保证。

| 规划项 | Seedance 2.0 中文对白漫剧 skill | Seedance 2.0 英文对白漫剧 skill |
| --- | --- | --- |
| 每组实际发声上限 | 80 字（含 80）；对白、旁白、画外声和内心 OS 均计入 | 60 个英文词（含 60）；对白、旁白、画外声和无线电均计入 |
| 1–2 句短对白 | 常规组 8 镜 | 常规组 8 镜 |
| 3 句及以上，或长对白／表演型对白 | 常规组 6 镜 | 常规组 6 镜 |
| 无对白纯打斗 | 9–12 镜 | 9–12 镜 |
| 其他无对白 | 常规组 9–10 镜 | 常规组 9–10 镜 |
| 完整组最低格数（含尾组） | 6 个有效格 | 6 个有效格 |

长对白把已批准的语音连续分配到说话镜、听者反应或交代站位的有效全景。中文超限按自然语义顺延；英文把放不下的下一整句移至下一组，单句超过 60 词须先确认调整。不得重说、删词、加速或用空镜凑数。

### 减少抽卡

把人物身份、服装、场景空间、机位、动作和镜头衔接的检查放到生视频之前，有问题先修故事板的对应格，再带着已确认的参考资产出片。这样可以减少因前期错误导致的重复生成，制作目标是**成片一次通过（免抽卡）**。

逐格核对可以覆盖 **100% 的故事板格子**。报纸、标牌、包装等需要读清的文字，以批准原文或参考图为准，出图后逐字核对。成片的首次通过率以实际验收结果为准。

### 分步制作

先准备剧名、本集大纲或剧本、已确认的主角名单和现有参考图。已有上一组时，把末镜和必要的交接状态也附上。大纲中的对白留空时，把有待确认的台词标出来，先完成现有内容的拆镜。

| 步骤 | 怎么做 | 看什么结果 |
| --- | --- | --- |
| 1. 贴大纲，拆分镜 | 让 Skill 按剧情动作、对白和场景变化拆镜、分组。逐镜写清景别、机位、动作和声源。 | 可审核的镜头清单与分组，保留已批准的原台词和前后组的交接。 |
| 2. 查缺并补齐关键参考 | 分镜稳定后，按人物、场景、道具盘点资产。优先打开并复用已批准且匹配的参考图，只补本组制作所需的缺项。 | 清楚看到哪些直接用、哪些要补。已定角色或场景缺正式参考时，先找回或补交批准原图。 |
| 3. 单独出故事板 | 用分镜和关键参考图，按组出 16:9 黑白线稿故事板，每格也保持 16:9。需要表现运动方向时加彩色辅助线。 | 故事板单独成图，按镜号顺序阅读。 |
| 4. 审核故事板 | 打开实图逐格及跨组看人物身份、景别、站位、动作、视线和对白对应。返修有问题的格，再复查相邻镜。 | 看过实图的故事板和需要返修的位置。 |
| 5. 补齐交付资产 | 根据已审故事板的实际机位补彩色场景净板，再按需补人物视角、道具和局部。需要完整制作包时，再整理逐镜说明、Seedance 2.0 提示词和分组 ZIP。 | 与成板对应的剩余参考图，或经过检查的完整组包。 |

分步开工时，选中 Skill 后可直接发这段。

```text
请把下面的中文大纲拆成详细分镜并分组。每镜写清景别、机位、实际入画者、动作起止和对白，保留原剧情与已批准台词。先交镜头清单和分组，等我看完再做缺资产分析。

剧名／集数：
已确认的主角：
已有参考图或上一组交接：
大纲或剧本：
```

### 在 Seedance 2.0 中使用组包

解压制作包，打开本组 `SD2_prompt.txt`。按照文件开头的 `@图1`、`@图2` 顺序上传本组图片，再复制整份提示词。在支持按上传顺序识别 `@图N` 的视频入口，各张图的引用已经写好，可直接粘贴使用，无需逐张重新绑定。中文版每组最多 80 个发声字；10、11、12 格默认分别分成 6＋4、6＋5、6＋6，整组格号连续。多页先传故事板，再按提示词清单上传其他参考。 多人镜头逐人写位置、状态和可见情绪；验收逐张记录实际图像尺寸和 100% 查看结果。

新版会核对 `@图` 序号、实际文件名、故事板顺序以及逐镜净板引用。逐镜场景行按 `@图N | 局部名或号 | 地点` 填，与生产 TXT 中的同镜号一致。旧包仅在明确使用 `--allow-legacy` 复验时沿用旧校验口径。

### 一键制作

**每次只提交预计成片时长不超过 90 秒的剧本。** 超过就按完整情节段拆批，逐批保留前一段的末镜状态。90 秒用于控制单次任务范围，具体分组仍按戏剧节拍、对白负荷和画面承接决定。对白密集、动作复杂或场景多时，拆成更短的批次。每个镜头要有明确的叙事或表演价值，避免重复拆同一动作。

选中 Skill 后，把下面这段和剧本一起发出。已有角色、道具和场景参考图可以随剧本附上。

```text
请一键制作下面这段中文剧本的全部故事板。单次预计成片时长上限为 90 秒。超过上限时，先按完整情节段拆批并列出边界，等我选定批次再生图。保留已批准的剧情和对白。

按顺序完成拆镜分组、资产缺口分析、必要参考补充、分组故事板生成和逐格核对。每个镜头只保留必要的叙事或表演信息。使用已有的批准资产，正式参考缺失时请告诉我缺哪一项。交付已完成的故事板、每组镜头清单和待补资产清单。

剧名／集数：
已确认的主角：
已有参考图或上一组交接：
剧本：
```

## English

Use this skill to turn an outline or script for a Chinese-language motion comic into a shot list, 16:9 line-art storyboards, and production references for ByteDance Seedance 2.0. Choose the step-by-step workflow for reviews between stages. Use the one-pass workflow for a short sequence with an established story and cast.

### Where to use it

- **ChatGPT Work** — If the skill is available in your account, select `Seedance 2.0 中文对白漫剧 skill` with `@`, then paste the outline or script. Do image work in a session with image generation and editing. [ChatGPT Skills documentation](https://learn.chatgpt.com/docs/build-skills)
- **GitHub Copilot** — Open this repository in VS Code, switch Copilot to Agent mode, and ask it to use `chinese-dialogue-motion-comic-skill`. Use it for shot breakdowns, asset inventories, image prompts, and review of available files. For images, use an image generation tool connected to your environment or take the shot group and references to a Work session with image generation. [Copilot Agent Skills documentation](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)
- **Suggested model** — Start with **GPT-6.2 Sol** at **High** reasoning effort. Try **Extra High** when available for dense dialogue, complex continuity across groups, or a one-pass run. Use the options available to your account and client. [ChatGPT Work models](https://learn.chatgpt.com/docs/models) · [Supported Copilot models](https://docs.github.com/en/copilot/reference/ai-models/supported-models)

### Reduce repeated generations

Check identities, costumes, scene geometry, camera placement, actions, and shot continuity on the storyboard before generating video. Fix the affected panels and carry approved references into video generation. This can reduce retries caused by avoidable setup errors. The production goal is to **pass on the first render (zero rerolls)**.

A panel-by-panel review can cover **100% of the storyboard panels**. Check readable text on newspapers, signs, or packaging against the approved copy or reference image. The first-pass rate for finished videos is determined by the review results.

### Step-by-step workflow

Provide the title, episode outline or script, approved leads, and existing reference images. If a previous group exists, attach its last shot and the continuity state it hands off. When an outline leaves dialogue open, flag those lines for confirmation and break down the material you have.

| Step | What to ask for | What to review |
| --- | --- | --- |
| 1. Paste the outline and break it into shots | Group shots by story beats, dialogue, and locations. Record framing, camera placement, action, and sound source. | A reviewable shot list and grouping that preserve approved dialogue and continuity between groups. |
| 2. Check and fill essential reference gaps | Once the shot list is stable, review character, location, and prop references. Open and reuse matching approved images, and fill gaps required for the current group. | A list of references to reuse or add. For an established character or location with a missing approved reference, recover or supply that reference first. |
| 3. Generate separate storyboard pages | Generate 16:9 black-and-white line-art pages by group from the shot list and references. Keep each panel 16:9 and use colored motion marks when needed. | Separate storyboard images with panels in shot order. |
| 4. Review the storyboards | Open the images to check identities, framing, positions, actions, eyelines, and dialogue within and between groups. After a panel repair, recheck adjacent shots. | Reviewed storyboard pages and a list of any panels that need repair. |
| 5. Complete production assets | Use the reviewed camera views to produce the remaining clean color scene plates, character views, and props as needed. For a full package, add shot notes, Seedance 2.0 prompts, and a group ZIP. | Remaining references matched to the boards, or a validated production package. |

Select the skill, then use this prompt for the first step.

```text
Break the Chinese outline below into detailed shots and storyboard groups. For each shot, record framing, camera placement, visible characters, action start and end, and dialogue. Preserve the approved story and dialogue in their original language. Deliver the shot list and grouping first. Wait for my review before auditing assets.

Show and episode:
Approved leads:
Existing references or previous-group handoff:
Outline or script:
```

### Use the group package in Seedance 2.0

Select **15 seconds** per group in the generation interface. This is a submission setting, not a target runtime for editing or a guarantee that all dialogue will fit.

Unzip the delivery and open the group's `SD2_prompt.txt`. Upload the images in the `@图1`, `@图2`, and subsequent order shown at the top, then paste the entire prompt. In video interfaces that resolve `@图N` by upload order, the references are already written and require no manual rebinding. The Chinese cap is 80 spoken characters. Groups of 10, 11 or 12 panels default to two storyboard pages: 6+4, 6+5 or 6+6. Upload both pages first, in order. In multi-person shots, specify each visible person’s position, state and visible emotion. Inspect every image at 100% and record its actual dimensions and findings.

Strict validation checks the numbered upload list against the actual files, board order, and each shot’s scene-plate binding. Use `@图N | plate label | location` in the scene line. Use `--allow-legacy` only when checking a historical package.

### One-pass workflow

**Submit a script with at most 90 seconds of estimated finished runtime per request.** Split longer scripts at complete story beats and carry the previous batch’s closing state into the next one. The 90-second limit controls request size. Group shots by story beats, dialogue, and visual continuity. Use shorter batches when dialogue, action, or locations increase complexity. Keep each shot tied to a distinct story or performance purpose.

Select the skill and send this prompt with your script and any approved references.

```text
Create all storyboard pages for the Chinese script below in one pass. Limit this request to 90 seconds of estimated finished runtime. If it exceeds the limit, identify complete story segments and wait for my batch selection before generating images. Preserve the approved story and dialogue.

Break down and group the shots, audit the references, fill essential gaps, generate the boards by group, and review the panels. Keep the shot count focused on story and performance. Reuse approved assets and flag specific missing approved references. Deliver the completed boards, the shot list for each group, and a list of any remaining assets.

Show and episode:
Approved leads:
Existing references or previous-group handoff:
Script:
```
