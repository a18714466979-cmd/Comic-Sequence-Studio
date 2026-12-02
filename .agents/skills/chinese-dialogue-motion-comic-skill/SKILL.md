---
name: chinese-dialogue-motion-comic-skill
description: 中文漫剧故事板制片流程 v14.8.10。用于《错位心动》等中文漫剧项目，或用户明确点名使用中文漫剧技能时。按批准剧本拆分镜、补充整集人物资产、组织单组九图参考与16:9线稿故事板、保留中文对白与文字、管理连续性并验证SD2制作交付ZIP。保留为独立的中文漫剧版本，不替代通用AI漫剧故事板制片流程。
---

# Produce AI Drama Storyboards

Version: 14.8.10. Use Seedance 2.0 (SD2) for this production workflow.

Turn a script section into independently usable storyboard groups and their supporting assets. Continuity and asset identity are more important than visual novelty. Formal delivery assets must be clear enough to feed directly to a video model.

## 人物资产按任务范围制作

- **整集人物资产补充**（全集人物建档、本集资产库）。按人物身份和本集造型/状态核对批准原图，已有合格视图直接复用，只补缺失、不清楚或状态不符的部分。每个缺失人物，无论主角还是配角，独立交付一张标准人物图：同一身份的正面全身、侧面全身、背面全身，加一幅放大的正面面部特写。作为独立角色建档的生物按其形态提供相应头部或主要识别部位特写。验收时打开最终图，逐项核对视角、脸和全身的识别细节、左右侧和服装装备状态。全集阶段不合并不同人物，不按单组九图压缩，也不因某角色只拍到背面而删减视角。
- **单一故事板组资产包**。从人物库挑选本组及下一组直接承接动作需要的批准视图，另行排版。主角保留三视图和放大正脸特写；配角默认保留正面全身，按镜头需要增加侧面、背面、转身或面部特写。每张配角合集最多四个不同身份，清晰度不足就拆图。组用图单独保存，保留完整人物原图。

## 图格比例、九图优化与运动标注（v14.8.8）

单组资产规划、生图、排版和校验前必须读取 [image-budget-layout.md](references/image-budget-layout.md)。每个故事板格子和场景局部画面均为16:9；保留优先级为故事板＞场景＞主角＞配角＞道具。超限按该文件顺序合并，允许紧张时1主角＋1配角合图、必要场景合图，最后才调整故事板；故事板主体为黑白线稿，用彩色辅助线和箭头指示人物/物体运动，辅助标记不进入成片。

## 多剧项目与主角确认（v14.8.5）

本账号默认制作中文漫剧。开始制作前确认当前剧名/项目、篇章、用户确认的主角名单及该剧批准资产。多个剧相互独立，不继承其他账号、《静默之上》、凯尔或其他历史剧的主角、世界观、资产或语言设定。主角名单或身份不清楚、存在冲突时，先向用户询问并等其确认，再拆镜、确定人物资产和生成；不得凭出镜频率猜测篇章主角。已确认的同一项目可直接沿用，切换项目重新核对。仅在篇章主角名单已明确且本组确实无篇章主角时，才按既定规则选择镜头主角。

单组九图中的主角每人保留完整正/侧/背全身三视图＋放大的正面面部特写；已批准且九图内清晰可用的单人/双人资产可直接沿用，不再强制固定配对。超九图按“道具→配角→主角→紧张时1主角＋1配角→场景→故事板”的顺序合并；人物单排横向、身份不变、必要视角不删，配角图最多4个身份，纯主角图最多2位主角，主配图恰好2个身份。详见 `image-budget-layout.md`（SKILL.md链接为 `references/image-budget-layout.md`）。

对白默认中文，保留用户确认的中文台词、说话人、语气和逐镜片段，两份TXT严格对应。已有外语剧本先形成中文对白稿并确认后制作，不静默翻译已锁定台词；用户明确指定的外语对白按其要求保留。字幕、UI/HUD、系统提示、标牌与拟声字允许中文，默认采用该剧批准文案；不要求加入任何本来没有的文字。参考资产标签和制作备注不得误当成片字幕。精确界面文案与标签优先确定性排版，避免生成乱码。

## Task scope and continuity gates

Before shot design, generation, or repair, read [production-continuity-gates.md](references/production-continuity-gates.md). It is mandatory for camera visibility, within-group action handoffs, physically reachable first/end frames, dialogue preservation, repair priority, and delivery scope. Its more specific visibility and scope rules qualify the general full-battle/full-package rules below.

Honor the user's requested deliverable: a text review, prompt, storyboard, single image, or keyframe pair is complete when that item is delivered. Apply the panel-count, nine-image, scene-set, and ZIP contract to full SD2 production groups; do not automatically expand a partial task into a full package. Group by meaningful beats, dialogue load, location, and continuity. Scripted seconds and suggested timecodes are estimates, not grouping targets or facts to preserve; use `待剪辑` when timing is unverified. Resolve thin or overfull beats through meaningful adjacent material or another group, never by silently deleting dialogue or padding action.

For every shot record `机位空间`, `可见范围`, `动作起止`, and `声源位置`. For every group record `对白保全核对`. Maintain the full off-screen roster in production continuity records; put only visible characters into the shot's image description and visible quantity lock. Specify an off-screen speaker as audio, not as a visible extra.

## Required Workflow

For a whole-episode character-library task, complete the episode rule above. For storyboard-group production, follow this order. Do not skip asset identity checks.

1. Inspect the script, current-conversation references, prior approved assets, previous storyboard groups, and the user's latest corrections.
2. Build a **continuity inventory** before generating anything:
   - recurring characters and their approved assets;
   - the current arc's established protagonist roster, based on the user's canon and approved production plan rather than a hard-coded character list;
   - established locations and their approved scene assets;
   - recurring props/equipment and their approved assets;
   - current costume, damage, equipment, lighting, and spatial state;
   - the current battle roster: who is present, active, injured, immobilized, departed, dead, consumed, or transformed;
   - each active character's current action phase, movement direction, screen direction, and last known position.
3. If a recurring character or established location is required but its approved reference cannot be found with reasonable effort, **pause asset generation and ask the user to provide that approved asset**. Do not redesign it from memory or substitute a similar-looking asset.
4. Rewrite the material as a detailed shot list. Use flexible suffixes such as `01A`, `01B`, `01C`; never force exactly four shots. Before grouping, run a **narrative-value audit** on the shot list: every retained shot must add at least one new story fact, causal step, spatial change, tactical change, emotional reaction, reveal, decision, or result state. Merge adjacent entries that show only the same action at slightly different progress points. Then run a **camera-rhythm audit**: assign every shot a deliberate scale, angle, emotional purpose, and transition function. Do not let an action sequence collapse into one repeated medium/wide setup. Use inserts, reaction close-ups, true reverses, impact cuts, or result shots only when they add a distinct dramatic function.
5. Lock scene identity, screen direction, character positions, costume/damage states, lighting, reusable props, and the scene's color-script / light-temperature logic. Record an explicit `本组进入状态` and `本组退出状态` for every planned group.
6. Divide the shots into Seedance 2.0 (SD2) storyboard groups according to the dialogue-based panel rules, the nine-image upload limit, and dramatic continuity; select 15 seconds in the video generation interface for every group. Before image generation, compare every previous-group last panel with the next-group first panel and repair any unmotivated action, position, or shot transition.
7. Audit assets only after the detailed shot list is stable. Every formal asset must be classified as `reuse approved`, `generate new`, or `in-frame only`.
8. Reuse approved formal assets directly wherever compatible; first record a reuse/new/repair inventory and estimated image-call budget. Generate only genuinely missing assets or targeted repairs. Apply the quota-aware details workflow below.
9. Generate each group's storyboard and formal assets at final readable resolution. **Do not use a master-board workflow for formal assets.** A formal delivery file must be created directly for its final purpose and final resolution. Never generate a mixed master asset/scene board and cut it into formal assets. Approved character-only formal sheets may be normalized as described under Character Asset Rules; this does not permit deriving formal scene or prop assets from overview/storyboard images. Storyboard sheets and intentionally consolidated final sheets (`other_characters`, permitted mixed character sheets, prop sheets, final `details`, documented packed scene sheets) may be multi-item layouts only because that layout itself is the final deliverable.
10. Write two distinct per-group text files: the authoritative production record (`<group>_shot_details.txt`) and the concise model-facing `SD2_prompt.txt`. The production record may retain audits and traceability; the SD2 prompt must contain only generation-relevant shot information and must not repeat archival metadata.
11. Add exact labels and panel IDs deterministically after image generation when needed.
12. Perform reverse audits from the storyboard to the assets:
    - every visible action-bearing or continuity-bearing character, including back-view crowds, is covered; no character sheet contains more than four identities; approved character-only views may be extracted and cleanly normalized without generation;
    - crowd identities are visually distinguishable where the audience can recognize them: do not reuse one face across medics, patients, soldiers, workers, or civilians; vary face shape, age, hair, body type, clothing silhouette, and injury state while preserving approved recurring identities;
    - every appearing established/selected protagonist has complete front/side/back full-body coverage and an enlarged face close-up; independent, paired, and documented 1+1 mixed sheets follow image-budget-layout.md without missing or duplicated identities;
    - every reused asset matches the correct project/arc/entity/state/timeline, not merely a similar name;
    - dead/departed named identities are not accidentally reused as current characters (for example, a dead `ADAPT-17` asset must be relabeled as generic `ADAPT` if used only as type reference);
    - every scene in the storyboard maps to the correct established location or a newly approved location, including each labeled local plate in compact mode;
    - every scene detail composite maps panel-by-panel to the exact local scene areas used in the storyboard, is delivered as a clean environment plate without people or transient action effects unless structurally inseparable, and was directly generated as the final color composite or assembled from approved matching clean plates, with targeted supplements only for unclear or structurally wrong essential areas;
    - every critical prop has a usable high-resolution asset;
    - every battle-state wide shot communicates its required combat relationship within the camera’s physical visibility;
    - every adjacent-group boundary preserves motion, position, screen direction, damage, held props, and cause/effect, or contains a deliberate bridge/ellipsis;
    - every character position is physically and tactically plausible relative to danger, cover, firing lanes, exits, obstacles, and intended movement; nobody appears accidentally under an enemy, inside a weapon line, or exposed without a scripted reason;
    - every named or otherwise unique identity has an exact per-panel quantity lock and is not duplicated by the image/video model;
    - no empty placeholder asset exists.
13. Validate the output, visually inspect all storyboards and assets, build the ZIP atomically, test ZIP CRC, verify its relative file paths, file count and SHA-256 contents against the validated delivery directory, then deliver the verified ZIP. **The task is not complete until the ZIP is delivered**, unless the user explicitly asks to stop earlier.

Read [workflow-standard.md](references/workflow-standard.md) before designing shots or images. Read [package-template.md](references/package-template.md) before creating folders, filenames, or TXT files.

## Grouping Rules

### 无对白常规组9—10格（v14.8.7）

无对白包含无对白动作、扫描、分析、闪回及认知段落；若有旁白、画外发声或内心OS，则仍计入发声字数与对白分类。常规无对白组使用9或10格；9格一张故事板，10格默认同组6＋4两张；仅九图优化最后阶段允许清晰合成1张10格图。内容不足9格时先合并相邻连贯内容，不能重复动作或新增剧情凑格；不能合并的批次末余量保留为待制作分镜，整集尾组按实际有效格数交付并说明。此规则替代旧的“无对白最多10格、可任意少格”。已交付旧包不自动重做。

### 总发声字数上限与顺延分组规则（v14.8.5）

先统计本组实际发声文字，再判定故事板格数。对白、画外同期声、旁白、内心OS均计入；只统计各镜实际播放的台词片段，不计说话人姓名、说明、对白编号、标点及空白。每个汉字、每位数字、每个英文字母各计1字；连续跨镜台词按片段累计，不把完整源句在每镜重复统计；剧本明确再次说出的重复台词仍计入。

- **每组总发声字数不得超过100字（含100字）。拟分组达到101字及以上时，必须将超出内容按语义、对白轮次、动作因果和表演转折顺延到下一组；不再采用“超过100字默认4格”。**可以在第100字之前选择自然切点，不机械截断句子，不删改批准台词，不改变剧情顺序。
- 单条长对白本身超过100字时，按自然分句或语义停顿跨组续说，保持同一对白编号；每组只记录实际播放片段，不能重读、漏字或改变说话人。各组进入/退出状态及声画衔接必须连续。
- **拆组后逐组重算字数和对白分类，再决定格数。**1—2句短对白8格；三句以上或存在长对白/表演型对白6格；无对白常规组9—10格（整集尾组例外）。不得沿用拆分前整段字数、句数或统一改为4格。
- 100字是每组发声上限。多人换话、哭腔停顿、动作及连续OS仍可在100字以内进一步拆组；吐字清楚、说话人明确，不吞字、不重读、不机械加速，不凑镜头。
- 保留全部批准对白及必要剧情。禁止在单格内拼多个独立镜头、删镜头或删台词。整集尾组按实际剩余有效格数交付；批次尾部不足格数按原待制作规则处理。尾组例外只放宽格数，不放宽100字发声上限。
- 在权威生产TXT记录 `总发声字数` 和 `对白保全核对`，记录跨组续说及全部台词去向；SD2提示词只保留实际执行片段和必要声画衔接，不放字数审计或对白编号。校验器从逐镜对白独立重算，101字及以上直接报错，即使声明为4格或整集尾组也不得通过；已交付旧包不自动改稿，仅显式旧版校验允许历史四格规则。

### 组间人物景别与反应镜头衔接（v14.8.5）

组间构图和动作衔接按 `references/production-continuity-gates.md` 的「相邻镜头、细拆与实图复核」执行。

对白不必全程对着说话人：保留说话人的关键表演，可让声音作为画外同期声连续播放，同时切到听者的委屈、隐忍、冷漠认同或理所当然等具体反应。只取当前剧情支持且有新情绪信息的反应，不凭空加入事件或对白；听者不代说、不做说话人口型，切镜不重读。声音跨组续说时，两组分别只写本组片段。

在权威生产TXT写 `组间镜头衔接核对`：明确上一组末镜及本组首镜的主体、景别、动作状态、轴线和所用连接方式；首组说明开场，末组说明结尾或下一组交接。SD2提示词仅保留具体执行需要的进入动作、声画承接、视线及机位约束，不复制审计说明。截图或实际视频暴露相似构图跳变时，优先修复该组边界及必要邻镜，不重设计批准身份和场景。


- **One group folder equals one coherent video-model storyboard task, with a required 15-second video generation setting.** Build groups around distinct narrative beats, dialogue capacity, location, and action continuity, not the source script's top-level number or estimated seconds. Adjacent source numbers may share a folder when continuity holds; one source number may span groups when its meaningful beats exceed a group's panel capacity.
- When total audible characters are at most 100, for a group with **one or two short spoken lines**, use exactly 8 storyboard panels for a regular group; apply the batch-tail/episode-ending exceptions below. Use the additional panels for meaningful setup, listener reaction, action causality, or the resulting state; never add repetitive filler.
- When total audible characters are at most 100, for a group with **three or more spoken lines, or any long/performance-heavy line**, use exactly 6 storyboard panels for a regular group; apply the batch-tail/episode-ending exceptions below.
- For a group with **no spoken dialogue and action/scan/analysis/memory/information beats**, use 9–10 panels for a regular group. If fewer than nine meaningful shots remain, merge coherent adjacent material; otherwise defer a batch-ending remainder under the pending-shot rule. An actual episode-ending group may use 1–8 meaningful panels with documented 整集尾组 and 尾组说明. Never pad shots to reach nine. Preserve scene, time, continuity, and causal boundaries.
- **For 10 panels, default to two storyboard sheets, `6 + 4`, inside the same group folder; only the final storyboard stage of the documented nine-image optimization may use one readable 10-panel sheet.** They share one continuous panel sequence, one authoritative production TXT, and one separate SD2 prompt, and count by actual delivered image files toward the nine-image upload limit.
- **One independent information unit equals one storyboard panel.** If a scan, flashback, analysis, HUD readout, route explanation, systems-understanding beat, or montage contains multiple independent images/locations/objects, split them into sequential panels. Do not place several mini-scenes, picture-in-picture windows, multi-location tiles, or poster-like information blocks inside one storyboard panel.
- A final synthesis/result panel may summarize connections only after the component information has been established in separate panels.
- Prefer a group boundary at a scene change, dialogue turn that needs its own performance, major reveal, or coherent action boundary. A location cut alone does not require a new folder: for two or more distinct scenes in one coherent task, test the compact multi-scene asset mode and the full nine-image count before splitting. Do not join unrelated material or pad a thin group.
- Keep one group independently usable by the video model. Duplicate the approved reference files that the group actually needs.
- Do not inflate or compress the shot count merely to fill a template.

### Dialogue classification and batch-tail exceptions

Count unique approved source dialogue records, not punctuation or camera cuts. A short emotional command, shout or reply remains short dialogue. Use the long/performance-heavy class for sustained speech requiring substantial pauses, emotional turns, or repeated interruptions; emotion alone does not trigger it. Enforce the 100-audible-character ceiling first and carry excess material into the next group at a natural semantic/action boundary; recount each group and apply the 6/8-panel dialogue classes. Set video generation to 15 seconds for each group; do not introduce timing probes or estimated-capacity gates.

At a batch boundary, if the remaining meaningful shots cannot fill the required 6/8 panels and cannot be coherently merged, defer their storyboard and production group. Preserve complete text records and IDs in top-level `待制作分镜.txt`; list exact pending IDs/count and handoff states in `README.txt`, explicitly stating they need grouping with the next batch and are neither omitted nor completed. Start the next batch with those pending shots and recheck continuity. Pending text is not an incomplete SB production folder and is not passed through full-group validation.

At the actual episode ending, deliver the remaining meaningful shots as one storyboard sheet without padding. Write `分组状态：整集尾组`, actual `格数`, and a concrete `尾组说明` confirming the episode ends here and has no following batch. This exception permits 1 to fewer-than-required 6/8 panels; all other asset, dialogue, nine-image and continuity rules still apply. Regular groups use `分组状态：常规`.

Give each approved dialogue record a stable source ID. Each panel uses `对白编号：D001` (multiple IDs separated by `；`, silent panels `无`) and `对白衔接：D001=首说` or `D001=续说`. A continuous line across camera cuts keeps the same ID, lists only its audible segment in each panel, and is counted once; a later deliberate repetition uses a new source ID. Keep these fields separate from spoken content, and map IDs to shots in `对白保全核对`.

### Anti-padding and action-density gate

- **Panel capacity is not a duration target.** Do not stretch a thin source beat by extending poses, approaches, reactions, or pauses to fill a nominal runtime.
- **Do not mechanically decompose one action into anticipation / execution / result, start / middle / end, or first / middle / last frame.** Split an action only when each resulting shot adds a distinct causal change, tactical reversal, spatial relationship, character reaction, reveal, or irreversible result.
- If two adjacent proposed shots use essentially the same subject, framing, camera axis, action purpose, and story state, and differ only because the motion has advanced slightly, merge them into one shot.
- Panel-count rules describe the storyboard format and task capacity; they are not quotas that authorize filler. An 8-panel or 6-panel task still needs meaningful progression in every panel.
- Avoid groups with only three or four meaningful images while the remaining panels repeat or prolong those images. When the source beat is thin, merge causally continuous adjacent material when appropriate. If none exists, defer a batch-ending remainder or deliver an actual episode-ending short group under the documented exception; never invent repeated beats.
- A pause is meaningful only when its duration itself changes audience understanding, tension, performance, or confirmation of a result. Do not use silence or held poses merely to consume runtime.
- Before image generation, summarize the unique narrative function of every proposed panel in a few words. If two summaries are interchangeable, the split is probably padding and must be revised.
- Use wide shots sparingly after geography is established. Prefer a readable medium, close-up, insert, or reaction when a wide shot would force the video model to control too many characters, effects, and spatial relationships without adding new geography.
- Every major attack, explosion, impact, door failure, or environmental change must receive a readable result or human reaction when that consequence matters. Do not stage a large event while nearby characters remain emotionally and physically unaffected.
- During long dialogue, keep the visual situation active. Specify urgency in voice, breath, gaze, posture, and interruption; maintain a parallel threat or task progression such as approaching footsteps, worsening fire, incoming fire, failing equipment, or another character reacting. Do not spend several consecutive panels on calm, unchanged talking heads while the script establishes immediate danger.

### Pursuit and tension gate

- Build every pursuit around changing distance and escalating options: establish pursuer and escape direction, reduce or temporarily widen the gap, introduce an obstacle or route decision, show a near-capture/impact, and end on a changed tactical state.
- Vary shot scale and camera relationship across the pursuit: geography, pursuer insert/close-up, pursued-character reaction, obstacle interaction, and consequence. Do not repeat the same running angle or keep pursuer and target at an unchanged distance.
- Preserve screen direction, route landmarks, and relative positions so faster cutting increases tension without destroying spatial comprehension.

### Cross-group handoff is mandatory

- The last panel of one group is a handoff state; the first panel of the next chronological group is its continuation. Review them side by side, even when they are stored in different folders.
- For the same place and continuous time, preserve action phase, movement vector, screen direction, body orientation, position, damage, held props, active effects, and the current roster. A running group must not silently restart with everyone standing still; a raised weapon must not reset to a lowered pose without an intervening action.
- Apply the adjacent-shot check in `references/production-continuity-gates.md` across the boundary. Preserve movement and spatial state when changing coverage; use a reaction or detail only when it adds a story beat.

## 景别交叉与动作机位

- 把相邻独立镜头（含组与组的边界）按全景／中景／近景／特写拉开，交叉使用环境关系、身体动作、关键细节和人物反应；不要同景别接同景别。不要仅换“中近景／近中景”等名称而保持相同可见范围与构图。真正的单机位连续动作应保留为一个镜头，不拆成多个相似镜头凑格。
- 让机位随新信息和动作状态改变。全景交代站位与结果，中景看动作及发力，特写看关键手脚与反应；顺序按剧情安排，不机械循环。相邻动作镜头同时检查摄影机物理位置、高低、斜前／侧面角度、人物朝向与背景透视，不让全组始终从同一视觉位置拍摄。
- 打斗按来势、闪避／格挡、重心变化、失衡／落地、战局结果和反应分配镜头，明确每镜进入和退出动作状态。不同攻防动作使用有动机的不同景别与角度，不能在一个固定大全景里完成全部攻防，也不重复起招、重击或同一落地过程。保留动作结果，非接触呈现时清楚写明省略的接触及可见结果。
- 变换机位必须保持轴线、视线、左右关系和可达空间；先用建立镜头／轴上镜头／有动机的过桥处理必要的轴线改变。用既定门、围栏、墙体、积水等锚点表现真实视差，不镜像背景、不改建筑、不凭空新增布景。固定运镜只表示该镜摄影机不动，不代表所有镜头共享同一机位；跟移或短推只在动作／情绪需要时使用。
- 生图前逐镜写入真实景别、机位和动作阶段；权威生产TXT增加组级 `景别衔接核对` 和逐镜 `动作阶段与机位变化`。视频提示词只保留具体可执行机位、运镜、可见动作及必要限制，不复制审计字段。交付前对照故事板、生产TXT和SD2提示词，景别／角度／动作状态必须一致；不能只改文字不改画面。初稿、故事板细拆、跨页与跨批的镜对及母子镜回查按上述连续性规则执行。

## Storyboard Rules

- 首轮沿用锁定页数，按已批准分镜以每页一次生图为默认方式。提示词按稳定镜号列全本页画格、格序、机位、入画者和表演，直接生成最终布局的高清整页。打开原图逐格及逐对验收。遇到缺漏或不合格格，以原页为底只修目标格，保留已通过区域，复查该格和相邻镜。准确格号和图例可在出图后加。
- Make every delivered storyboard image and each individual shot picture area exactly 16:9; keep labels outside the picture area and preserve proportions with fitted cells and margins.
- Keep storyboard subjects and environments as **high-clarity black-and-white line art with colored motion guide lines/arrows**, following image-budget-layout.md. Do not return fully colored subjects, painterly gray renders, faint edge extraction, blurred tracing, or low-contrast gray outlines.
- Use strong readable silhouettes and clean contour lines. Prefer a white background and avoid filled tone blocks. Use only minimal light-gray separation when it is essential to distinguish overlapping bodies, depth, or collision; never use large black/gray fills, gray-wash rendering, or cinematic shading.
- Do not create storyboard panels by simply applying an edge filter to a dark color render.
- Do not mix formal color asset sheets into the storyboard page. The drawing stays black-and-white; colored motion annotations are a separate production overlay, never final-video objects or effects.
- Keep every panel legible: explicit action, stable axis, distinct shot scale, and clear character placement.
- Design the sequence for intentional scale and angle progression. Apply the established scale and angle checks to every pair of independent shots in playback order, including reaction cutaways. For threat beats, use the clearest combination of threat detail, victim reaction, spatial consequence, and escape/decision rather than defaulting to repeated wide or medium coverage.
- Treat emotion and atmosphere as visible action. Fear, urgency, hesitation, resolve, exhaustion, and shock must be expressed through face, eyeline, breath, body tension, hand action, interruption, or interaction with the environment; do not rely on dialogue text alone.
- Block every person against a concrete spatial reason: cover, exit, patient, console, firing lane, obstacle, or target. Check that allies are not under enemies, inside weapon lines, or inexplicably exposed. If unsafe exposure is intentional, state the cause in the TXT.
- A storyboard must visualize the approved detailed shot list, but it must not re-expand a concise shot into several near-identical frames. Do not use separate cells merely as a first frame, in-between frame, and last frame of one unchanged action. Motion interpolation belongs to the video model; storyboard cells are reserved for meaningful cinematic or narrative changes.
- Distinguish an empty environment establishing shot from a **battle-state wide shot**. An environment-only establishing shot may be empty only when its purpose is to establish a new location before action begins. A battle geography wide shot must show the spatial relationships necessary for its particular narrative purpose within the camera’s physically visible area. Establish other relevant sectors in adjacent shots; never force hidden, wall-separated, or off-screen forces into one frame.
- In a battle-state wide shot, show only the relevant forces and objectives physically visible from that camera; use the production roster to preserve everyone else off-screen. Do not isolate the transformed boss if the battle is still occurring around them. Do not reintroduce anyone who is dead, consumed, departed, or currently incapable of acting.
- Every panel containing named or otherwise unique identities must have an exact quantity plan. A turnaround, face close-up, side view, or back view in a reference sheet describes the same one person and must never become multiple on-screen instances. Motion blur may trail one body but must not form a second complete body.
- Do not clone one civilian/medic/patient/soldier design across a recognizable crowd. Recurring identities stay locked; supporting identities shown clearly must have distinct faces and silhouettes, and their corresponding `other_characters` coverage must preserve those differences.
- **Do not create a panel-within-panel storyboard layout.** Each storyboard cell represents one video shot or one independent information beat. A cell must not contain several smaller cinematic frames, split-screen memories, multi-object scan tiles, or montage thumbnails that the video model would need to interpret as separate shots.
- **Global image-generation standard (always apply):** `干净的电影级3D渲染，平滑的明暗过渡，克制表面纹理，保留清晰的大色块和主体轮廓。不要胶片颗粒、污点、过度毛孔、过度锐化和密集的人工微纹理。` For storyboard sheets, preserve the required monochrome line-art format while applying the same cleanliness, silhouette clarity, restrained texture, and no-grain/no-microtexture principles; do not convert storyboards into color 3D renders.
- Keep interfaces simple during generation; place exact HUD, dialogue, signage, and panel IDs afterward.
- Before approving any firing/aiming panel, trace the weapon line from muzzle to intended target. Keep allies outside that line, preserve the target side across reverse angles, and never let a camera reversal make a character appear to fire at a friendly unless the script explicitly requires it.
- In combat, describe the impact on every struck character, creature, or robot whose fate matters: recoil, injury, fall, disablement, or death as established by the script. The hit and immediate reaction may occur in the same shot; the next shot must preserve the result. Do not leave a major attack as an effect without its consequence.

## Multi-content Image Layout

- This rule applies to every final composite image, including character sheets, prop sheets, scene-detail composites, and any other asset board.
- **When one image contains exactly three content units, never stack all three in one vertical column.** Choose a readable non-vertical arrangement. Scene picture cells must each stay 16:9 under image-budget-layout.md; resize proportionally inside layout slots rather than stretching a wide bottom cell.
- Preserve the final 16:9 canvas, balanced visual weight, useful subject scale, and clear separation. Do not create excessive empty space merely to preserve a template.
- Visible identity/content labels on formal assets must use the canonical Chinese names and must match the Chinese names used in the authoritative TXT. Machine-readable structural filename tokens such as `storyboard`, `protagonist`, `other_characters`, `props`, `scene`, `main`, `reverse`, and `details` may remain English; the semantic character, creature, prop, and scene names must be Chinese.

## Character Asset Rules

### Character identity and arc/state lock

- **Approved recurring-character assets have priority over all newly generated character art.**
- Before using any approved asset, verify all of the following: `series/project`, `arc/chapter`, `entity identity`, `current state`, and `timeline status`.
- **Same or similar name is not enough.** An asset from another arc, an earlier state, or a different entity must not be substituted merely because the design category is similar.
- If several candidate assets exist and the correct arc/state cannot be determined confidently, **pause and ask the user which approved asset is correct**.
- If a recurring character is known to have an approved design but its formal asset cannot be located with reasonable effort, **pause character-asset generation and ask the user to provide it**. Do not redesign it from memory.
- A dead, departed, transformed, or superseded named character asset must not be delivered as if that exact identity were currently on screen. It may be used only as a **visual-type reference** when continuity explicitly establishes that later subjects share that design language.
  - Example: if `ADAPT-17` is dead, later residual subjects may use the approved ADAPT visual language, but the delivered asset must be relabeled generically such as `ADAPT`, `Residual ADAPT`, or `ADAPT Subject A/B`; do not keep the dead character's name/ID.
- Treat every named character and stable unique ID as a singleton unless the script explicitly establishes multiples: `维拉×1`, `凯尔×1`, `圣徒×1`, `S-13×1`, etc. Generic enemy/crowd archetypes may use an explicit number or range. Never allow clone, mirror duplicate, background duplicate, residual full-body double, or a second complete figure copied from another reference view.

### 单一故事板组的人物资产交付排版

- Determine the established protagonist roster from the current arc's approved canon. Do not hard-code protagonist status to Kyle, Vera, Zoe, or any other fixed pair.
- Reuse approved independent or paired protagonist assets when clear and within nine images. When over budget, follow image-budget-layout.md: props first, supporting characters second, then pair protagonists at no more than two protagonists per pure protagonist sheet; only if still over budget may one protagonist share a horizontal sheet with exactly one supporting identity. Preserve all protagonist turnarounds and face close-ups.
- Only after the project protagonist roster is confirmed and no established protagonist appears in the group, select one **shot protagonist** from the visible character-like entities. Use the entity with the most meaningful panel appearances; when appearance counts are close, prioritize the person, creature, robot, AI unit, or other stable entity whose storyboard coverage includes a side view, back view, turning-away view, or movement away from camera. Deliver complete Chinese-labeled front/side/back coverage and a face close-up for that shot protagonist; an independent sheet or documented 1+1 mixed sheet is valid. If the group contains no character-like entity at all, record that exception in `主角判定` and do not invent one.
- **Every character sheet may contain at most four distinct character identities.** This limit includes named people, stable crowd archetypes, enemy types, and creatures. Never squeeze five or more identities into one sheet.
- Consolidate visible character-like entities that are neither established protagonists nor the selected shot protagonist into numbered 16:9 sheets such as `other_characters_01_七号与医护_16x9.png`, `other_characters_02_壁行兽与守军_16x9.png`. Use one sheet when four or fewer identities fit; add another sheet when the count exceeds four. This includes:
  - named supporting characters such as Niko, Oren, Marlowe, etc.;
  - action-bearing residents, miners, guards, workers, followers, and other NPC groups;
  - identifiable back-view crowds when they participate in the action or must remain continuous;
  - enemy units, ADAPT subjects, monsters, and other character-like creatures.
- Build supporting-character sheets by directly reusing approved character pixels whenever possible: extract needed approved views, remove source backgrounds/borders, scale proportionally, align ground lines and spacing, and add deterministic Chinese labels. Preserve face, body proportions, costume, equipment, and damage. This clean normalization is allowed; raw screenshot rectangles, mismatched backgrounds, clipped bodies, and crude collages are forbidden. Generate supplements only for missing required views, insufficient resolution, or incompatible state. Keep supporting identities in numbered consolidated sheets.
- A `main_characters` sheet may contain **at most two protagonists** and must use a **single horizontal left-right arrangement**. Both protagonists share one ground line, consistent camera scale, and preserved relative height; each protagonist's front/side/back full-body turnaround stays inside that protagonist's horizontal region. **Vertical stacking, 2×2 grids, top/bottom rows, unequal “one large / one small” layouts, and card-window layouts are forbidden.** Every protagonist must also have an enlarged front-facing face close-up in that same sheet, including both identities in a paired sheet. Equipment close-ups remain optional. Keep full bodies and face close-ups readable without shrinking or distorting them; increase useful output resolution; if pairing stays unreadable, retain separate approved sheets and try the remaining budget stages before splitting the video group. Never omit a required face close-up to make the layout fit.
- **主角面部特写硬门槛**：篇章主角、镜头主角、独立及合并主角，每位均须在自己的正式人物资产同图交付完整正/侧/背全身三视图＋一幅放大的正面面部特写。特写完整显示脸部、发型和关键身份特征，与全身视图的五官、服装、伤势、义眼等状态一致；不能用小头像或全身图中的小脸代替。沿用批准形象，已有资产缺特写时只补缺项，不重设人物。各身份仍单排横向，各自特写在自己的横向区域内；特写与三视图属于同一身份，不增加人数。
- **其他人物特写**：单张 `other_characters` 含1—2个不同身份时可加正面面部特写，但不强制；3个及以上可省略，优先保证实际需要的视角、脸部、服装、装备与全身轮廓清晰。人数按不同身份统计，不按视图数统计；不得因添加可选特写而省略必需侧面/背面/转身视角。
- 配角默认提供正面全身；侧面、背面及转身所需视角由本组全部分镜和下一组直接承接动作决定，与合集人数无关。篇章主角、镜头主角及合并主角仍必须完整正侧背三视图。
- If the group contains only its established/shot protagonist and no other character-like entity requiring continuity, omit `other_characters` completely.
- **Never deliver an empty, blank, placeholder, or “none” character sheet.**
- Purely distant, anonymous, non-acting environmental silhouettes may remain only in the scene asset. Once a crowd walks, boards, fights, repairs, blocks, evacuates, reacts as a group, or otherwise participates in the storyboard action, it needs character-asset coverage in `other_characters` or a permitted 1+1 mixed sheet.
- For supporting identities, provide a front full-body view plus side/back/turning views actually needed by all shots in this group and directly continuing action in the next group, regardless of the number of identities. Reuse approved coverage before supplementing. Established and selected shot protagonists always retain full front/side/back coverage.
- For crowds/uniform units, use a compact stable archetype lineup rather than inventing every individual.
- Final `other_characters` presentation must resemble a production character lineup, not a scrapbook. **All identities on one sheet must be arranged in one horizontal row on a shared ground line and a consistent visual scale.** Do not use top/bottom rows, 2×2 grids, stacked cards, overlapping source-page borders, mismatched source backgrounds, clipped feet/heads, arbitrary zoom differences, or raw source-image rectangles. Preserve believable relative height. If extreme scale differences (for example a giant creature beside a child) would make any identity unreadable, split them across sheets instead of falsifying scale. Each identity receives a front full-body view plus only the side/back/turning views actually required; those extra views must remain inside that identity's own horizontal slot. The four-identity limit is a ceiling, not a target: split earlier whenever required views would make faces, costumes, equipment, or body proportions too small to read.
- Every multi-character sheet must carry deterministic, correctly spelled identity labels added after generation; the viewer must never need to guess who is who.
- Perform a **reverse character audit from every storyboard panel** before delivery. A back-facing resident or partially visible action participant still counts.

## Prop Asset Rules

- Derive the prop list from the final storyboard panel by panel. Deliver only props that are actually visible, handled, activated, damaged, or required for the action causality in this group. Remove weapons, equipment, and decorative objects that appear in a source reference but are not used by this storyboard.
- Combine the group's actual formal props into one or more 16:9 prop sheets as needed for legibility.
- **Formal prop assets must be independently rendered at high resolution.**
- A formal prop sheet must show actual production-usable object designs: clear three-dimensional form, proportions, material, interface/connection points, and identifying details when relevant.
- **Do not deliver simple icons, geometric placeholders, wireframe diagrams, flat schematic symbols, stick-figure drawings, or empty UI boxes as prop assets.**
- **HUD/UI is part of the group's prop-asset category.** If any HUD or interface appears in the storyboard, include it in the reverse prop audit, label it by its Chinese content name, and count its delivered image toward both prop assets and the nine-image limit. It may share the consolidated `props_16x9` sheet with physical props when all items remain legible, or use a dedicated filename containing `props_hud`; it must never replace or hide physical props that the same storyboard actually uses.
- Storyboard panels, analysis collages, contact sheets, and overview images are reference-only. **Never crop, enlarge, or extract a formal prop asset from them.**
- Generate the final prop sheet directly at its delivery resolution. List the props by planned region and specify each one's name, shape, functional features and state. Review each region and repair only the failed area, preserving the accepted regions. Keep prop sheets separate from storyboards and clean scene details.
- Every multi-prop sheet must carry deterministic, correctly spelled labels for each prop and each displayed functional detail. Do not rely on the image model to write labels.
- Use clean cinematic high-end 3D rendering, smooth tonal transitions, restrained texture, clear large forms, and readable silhouettes.

## Scene Asset Rules

### Scene identity comes first

- Determine each scene **from the storyboard itself**, panel by panel.
- Match that scene to its established location identity before generating assets.
- Similar visual style is not sufficient. An underground industrial hall cannot substitute for an established SEEK repair station merely because both are industrial.
- If the storyboard returns to a previously established location, reuse that location's approved spatial design and generate only the missing state/view required by the current sequence.
- If the correct established scene reference cannot be found, **pause scene generation and ask the user for the approved location reference** rather than inventing a replacement.

### Formal scene assets: standard or compact multi-scene mode

Absent documented nine-image scene consolidation, a group with one distinct scene uses standard mode. Groups with two or more coherent scenes may choose compact mode; standard mode remains valid if readable and within nine images. For each distinct storyboard scene, deliver three separate 16:9 images:

1. **main / normal view** — one complete normal-view image of the actual scene;
2. **reverse view** — one genuine reverse image from the opposite side looking back into the same space;
3. **details** — one local-detail composite containing only the local areas actually used in that storyboard scene.

In standard mode, deliver these three formal images per scene; the documented 九图合并 mode may pack complete approved views into final sheets as defined in image-budget-layout.md. Preserve that scene's dominant hue, color temperature, accent lights, materials, exposure, and persistent architectural colors.

**Compact multi-scene exception:** When one coherent group contains **two or more distinct scenes**, it may omit all `main` and `reverse` files and deliver **one to three** 16:9 `scene_多场景局部_details_01_16x9.png` through `..._03_16x9.png` files instead. These are group-level **high-resolution clean environment composites reconstructed/generated from the storyboard framing with all people, creatures and transient effects removed**, covering only the local areas actually framed or causally used in that group's storyboard. Every local area must remain independently readable at delivery resolution; a tiny thumbnail or generic establishing view is not an acceptable substitute. If one composite makes any required local plate too small, use a second or third details sheet. Prioritize one direct generation/edit of the complete final color composite from the approved storyboard and formal scene references; supplement only unclear or structurally wrong essential areas. Label every view with its scene name and local-area name, mapped to its panel ID in `场景局部对应表`. Keep each location's distinct color and lighting logic. Never use a generic shared texture board, crop from an overview, or reuse one location's detail to represent another. Record `场景资产模式：多场景局部` and `场景清单：` with at least two distinct locations in the TXT. Count storyboard, characters, props, and all scene sheets toward nine images; combine the group's actually used props in one readable labeled prop sheet when practical. If still over nine, complete the remaining ordered optimization in image-budget-layout.md before splitting at a coherent beat; unreadable required plates must not be forced into a sheet. This exception is optional and does not justify joining unrelated scenes.

### Quota-aware clean scene-detail composites

Reuse approved formal assets directly whenever their project, identity, state, timeline, location, view and resolution match. Using an existing asset only as a generation reference is not direct reuse. Before generation, report a concise reuse/new/repair inventory and an estimated call budget; proceed within an already-authorized complete workflow without another approval.

**In standard mode, prioritize one call per scene for that scene’s full-color, people-free `details` composite. In compact mode, prioritize one group-level sheet, adding up to three sheets only when needed for legibility. One-call-first is a preference, not a one-file cap.** Use the approved storyboard sheet(s) as camera/composition references and the approved formal scene assets as geometry/color references. Preserve every required shot's actual camera position, angle, fixed architecture and persistent structural damage. Remove people, creatures, transient smoke/fire, flying fragments, targeting beams and other instantaneous effects. Color must come from the approved scene assets, never from arbitrary invention or the monochrome storyboard.

按最终交付图位直接生成彩色净板合辑。提示词逐区写明对应镜号、地点、实际机位和可见结构。打开原图逐区验收，在已有合辑中只修不清楚或结构错误的区域。中文局部可按实际区域与必要机位去重，只有同一已验收局部确实覆盖各格机位、结构和状态时才映射多个格号。匹配的批准净板可复用，按本组实际机位整理。

The complete directly generated color composite is a final-purpose `details` asset, not a master board to cut apart. Do not crop, zoom or enlarge portions of storyboards, main/reverse views or overview boards into formal local assets. Deterministic labels, numbering and composition of approved plates do not need new image generation. Labels must be Chinese and match `场景局部对应表`. All local views must remain readable at delivered resolution; if one sheet cannot cover them clearly, use the mode's allowed additional sheets or split at a coherent beat. Keep standard scene-set counts, compact-mode eligibility and the nine-image limit unchanged.

### Formal Scene Generation Hard Gate

Apply this gate **before every image-generation call for a standard-mode `main` or `reverse` asset**. All `details` sheets follow the quota-aware clean scene-detail composite workflow above; its one-call multi-view layout exception does not apply to `main` or `reverse` source plates. Documented 九图合并 packing may assemble those complete approved source plates afterward; it does not permit board-cropping or change their single-view generation gate.

- **One generation call = one scene + one camera view + one full-frame 16:9 image.** For `main`, generate only `main`. For `reverse`, generate only `reverse`. Never request `main + reverse`, several scenes, several angles, or scene + character/prop content in the same call.
- The generation request for formal `main` / `reverse` must describe the result as **one complete cinematic environment frame from one camera position**. Do not frame the request as an `asset sheet`, `reference board`, `concept board`, `layout`, `grid`, `multi-view`, `collage`, `overview`, `contact sheet`, `合集`, `拼版`, `多视角`, `资产板`, or `总览板`.
- **No visible presentation layer is allowed in formal `main` / `reverse`:** no title, caption, label, border, frame, thumbnail, inset, panel number, HUD copy, multi-cell layout, or explanatory text. The scene itself must fill the canvas.
- Do not include unrelated characters, props, other scene variants, or alternate cameras merely to make the image feel like a production reference page. If a story-critical fixed prop is architecturally part of the location, it may remain naturally in the environment; otherwise keep the formal scene image focused on the location.
- If an approved scene reference is monochrome/gray but the formal asset must be color, **preserve its geometry and spatial identity while regenerating or color-restoring it with the locked color script**. Do not deliver the monochrome reference as the final formal scene asset.
- **Failure stop rule:** if a generated `main` / `reverse` returns as a collage, board, grid, multi-view sheet, labeled presentation, or near-monochrome scene, mark it failed immediately. Do not spend repeated generations by reissuing essentially the same request with more negative wording. Change to an isolated single-scene generation path using only the locked scene identity/reference and one camera description. If no reliable isolated path is available, stop and tell the user rather than burning additional image quota.
- A failed collage/board may be kept only as `reference only`; **never crop it into a formal scene asset**.
- Outside documented 九图合并 scene packing, `details`, including compact multi-scene local sheets, is the scene deliverable that may be a composite, and is prioritized as one directly generated final-purpose color composite; separate local rendering is a targeted supplement, not a prerequisite.
- Every local view inside `details` must be labeled deterministically with its content name after composition. Do not put labels on `main` or `reverse`.

Additional requirements:

- `main` and `reverse` must be standalone full-scene images generated as separate final assets, not explanatory layouts or multi-angle collages. **`reverse` must never be created by horizontal flip, mirror transform, or left-right reflection of `main`.**
- A genuine reverse view moves the camera to the opposite side of the established space and looks back toward the original camera position. The same doors, corridors, machines, platform edges, pipes, and architectural landmarks must resolve consistently from the opposite side. Moving the camera slightly while continuing to look in the same direction, or mirroring the image, is **not** a reverse.
- `main` and `reverse` must preserve the same doors, corridors, major devices, architectural proportions, and relative spatial positions.
- `details` is prioritized as **one full-color clean composite per scene in standard mode, or one to three group-level sheets in compact mode**, preserving required shot cameras and fixed structures from approved references; render individual local supplements only for unclear or structurally wrong essential areas. Matching approved clean plates may be reused and composed. Do not crop, zoom, enlarge, or extract the detail panels from `main`, `reverse`, the storyboard, a contact sheet, or any overview image.
- `details` is not a generic texture/detail library. Build it only from local areas actually framed or causally used in the storyboard, and list each local view with its panel IDs in `场景局部对应表`. Every local view must read as a clean environment plate: keep fixed architecture, doors, windows, pipes, consoles, platforms, cover, and persistent structural damage; remove characters, creatures, temporary smoke/fire/debris, aiming beams, and transient action effects unless an element is physically inseparable from the location.
- Do not substitute one generic scene image for several different locations.
- Do not crop formal scene assets from storyboards, contact sheets, analysis collages, moodboards, multi-panel overview images, **or from the scene `main` / `reverse` images themselves**.
- Generate formal scene files directly for their final purpose, using the one-call-first workflow above for details; they must be rendered in clean cinematic high-end 3D: smooth tonal transitions, restrained surface texture, clear large color blocks/forms, and strong silhouettes. Avoid film grain, stains, oversharpening, and dense artificial micro-texture.
- **Scene color and lighting are continuity-critical video inputs, not cosmetic extras.** Video models inherit scene hue, light color, shadow character, and material response from the scene assets, then apply those conditions onto characters. Therefore formal scene assets must not read as near-black-and-white, gray-washed, or effectively desaturated images.
- Every formal scene must establish a readable **color script** with a clear dominant hue family and at least one supporting color temperature or accent light. Typical industrial handling: cold blue/cyan environmental light plus controlled warm amber work lights, with small functional accent colors such as red warning lights or green status lights when story-appropriate.
- Do not let neutral white light become the only effective illumination. Metals, glass, floors, walls, and atmosphere must show environmental color response; dark industrial scenes may remain dark, but they must not collapse into black-gray-white only.
- Any scene area where characters perform must preserve plausible skin tone and clothing color separation under the established lighting. If placing a character into the scene would make them read as grayscale or nearly colorless, regenerate the scene asset.
- `main`, `reverse`, and `details` for the same scene must share the same color-script logic and lighting family. Do not make one image color-rich while the others drift into flat gray desaturation.
- If a scene thumbnail reads like an almost monochrome image at first glance, treat that as a failure and regenerate before delivery.

## Asset Audit

Classify every needed visual as one of:

- `reuse approved`: an approved formal asset already exists and must be reused;
- `generate new`: a formal continuity-critical asset is genuinely missing and must be generated independently at final resolution;
- `in-frame only`: smoke, sparks, fragments, transient leaks/damage, temporary light effects, or one-off elements that do not need a formal standalone asset;
- `reference only`: storyboard pages, moodboards, contact sheets, analysis collages, screenshots, overview boards, and any temporary master asset board. These may guide generation but **cannot themselves be cropped, mirrored, split, enlarged, or renamed into formal character/scene/prop assets**.

Do **not** use a formal-delivery category that allows “crop/derive from overview.” Formal scene and prop assets are either approved originals or independently generated final-resolution assets.

Report the audit before generation when the user has not already approved the exact set. If the user has asked for the complete automatic workflow, do not interrupt for routine decisions; only pause when a required approved recurring-character or established-location asset is missing or ambiguous.

## Production TXT and SD2 Prompt

Also record `九图优化记录`, `图格布局`, `图格比例核对` and `故事板运动标注` as defined in image-budget-layout.md. These are production audits, not SD2 prompt fields. Strict validation measures the declared individual-cell geometry; visual review must confirm the declarations match the actual image.

Include **two separate text files** in every full group: one authoritative production record and one concise SD2 prompt. The production record is authoritative for continuity, auditability, dialogue preservation, asset mapping, and packaging; `SD2_prompt.txt` is only the model-facing generation prompt. Record `视频任务时长：15秒` for the required video generation setting; do not derive grouping from estimated shot seconds. Classify the group as `对白规格：无对白`、`对白规格：1-2句短对白` 、`对白规格：三句以上或长对白`. Add group-level `本组进入状态` and `本组退出状态`; these must describe the inherited/open handoff state, not merely repeat the plot title. For each panel record: panel ID, time range (`待剪辑` when unverified), shot size, camera angle, camera movement, action/composition, character positions, exact `唯一角色数量锁定`, approved Chinese dialogue, sound, continuity, and essential video-model constraints.

The authoritative production record may retain the detailed audit fields needed for traceability. Do not force it to serve as the SD2 prompt. Keep `SD2_prompt.txt` concise because video-model context is limited. Put shared group constraints once at the top, then only shot-specific information under each shot; do not repeat the same continuity boilerplate eight times.

Add a compact `人物资产核对` section. List only the characters/groups actually present; do not create empty categories merely for template completeness. Record each numbered character sheet and the identities it contains, with no more than four identities per sheet. Use `其他人物合集：无` only when genuinely none are present.

Add one `辅助标记约束` field: 彩色辅助线、箭头、轨迹、图例和参考标签仅说明运动，不得出现在成片，不得作为道具、光束或特效。Include this same concise constraint once in SD2_prompt.txt.

Add one `视频上色约束` field stating that every final video frame must use the delivered color character, scene, and actually present prop references for color and material rendering. The storyboard controls shots, staging, composition, and action only. Final video must contain no black-and-white, grayscale, uncolored, or line-art frame. Do not put storyboard-production restrictions such as `故事板不得添加彩色、灰洗或任何色块` into the TXT/video prompt.

必须保留 `视频文字约束`：成片字幕、标牌、UI/HUD、系统提示及拟声字允许中文，采用当前剧批准文案；参考资产标签不自动进入成片。

Add one concise `主角判定` field naming the appearing established protagonist assets or, when none appears, the selected shot protagonist and the reason for selection. Add one `武器轴线核对` field; write `无` when no aiming/firing action exists, otherwise record shooter, intended target side, and ally-safe muzzle line.

Add concise group-level fields `镜头节奏核对`, `空间合理性核对`, `群像差异化核对`, and `追击节奏核对`. Use `无追击` only when no pursuit occurs. For each panel add `本格新增叙事功能`, `情绪/表演`, and `环境威胁/视觉副线`; these fields must contain concrete shot-specific content rather than generic adjectives. Add `场景局部对应表`, mapping each `details` local view to the storyboard panel(s) that use it and confirming it is a clean environment plate. In compact mode, map every local view to a sheet number, distinct scene, and panel ID.

Use Chinese production field labels by default: `分组`、`覆盖段落`、`视频任务时长`、`对白规格`、`总发声字数`、`格数`、`组间镜头衔接核对`、`本组进入状态`、`本组退出状态`、`连续性锁定`、`主角判定`、`武器轴线核对`、`镜头节奏核对`、`空间合理性核对`、`群像差异化核对`、`追击节奏核对`、`分镜`、`时间码`、`景别`、`机位/角度`、`运镜`、`画面/事件`、`人物站位`、`唯一角色数量锁定`、`本格新增叙事功能`、`情绪/表演`、`环境威胁/视觉副线`、`对白`、`声音`、`连续性`、`视频模型约束`、`视频上色约束`、`视频文字约束`、`场景局部对应表`、`人物资产核对`、`人物资产分表`、`其他人物合集`、`资产清单`. In compact mode also use `场景资产模式` and `场景清单`.

For `唯一角色数量锁定`, list every named/stable unique identity visible in that panel with an exact count, for example `维拉×1；凯尔×1；第一教主×1；S-13×1；教会猎手×6` or an explicit generic range when exact background extras are intentionally flexible; write `无` only when no person or character-like entity is visible. Add the direct video constraint: unique named identities must not be cloned, mirrored, repeated in the background, or reconstructed from multiple reference views. A battle wide must include the relevant visible sides while obeying these exact singleton counts and physical occlusion.

对白字段默认使用中文说话人姓名＋用户确认的中文台词，例如 `对白：角色甲：“快走。”`；多人分别标明，无对白写 `对白：无`。不省略说话人，不添加未经批准的翻译或台词。

If timing is not reliable, use `待剪辑` or `未指定`; never invent exact timestamps.

## Delivery Contract

A batch with explicitly documented deferred tail shots is complete for the finished production groups plus pending text; do not describe pending storyboards as finished. The episode-ending exception above qualifies normal panel counts.


- Give every coherent storyboard group its own folder; do not mirror source numbering or estimated seconds mechanically.
- Include:
  - storyboard sheet(s);
  - approved independent/paired protagonist sheets, or documented 1-protagonist + 1-supporting-character sheets under image-budget-layout.md; every protagonist keeps complete Chinese-labeled turnarounds and an enlarged face close-up;
  - numbered consolidated `other_characters` sheets for visible/action-bearing/continuity-bearing entities not already covered by permitted mixed sheets, with at most four identities per sheet;
  - no separate supporting-character files outside numbered other_characters or permitted 1+1 mixed sheets;
  - formal prop sheet(s) **only when the group has formal props that need standalone reference**;
  - standard mode: the three-image formal scene set for every distinct scene (`main`, `reverse`, `details`); or compact mode for at least two coherent scenes with one to three local sheets; or documented 九图合并 scene sheets preserving the applicable complete source views;
  - one authoritative `<group>_shot_details.txt` recording `总发声字数` and `组间镜头衔接核对`, plus one separate `SD2_prompt.txt`.
- Count every final upload image; the total must not exceed nine. Follow image-budget-layout.md in order: remove unused/duplicate content, consolidate props, supporting characters, protagonists, permitted 1+1 mixed characters, scenes, and only then storyboard sheets. Preserve required views, identities, per-cell 16:9 geometry and readability. If all valid packing fails, split at a coherent narrative beat and recheck dialogue and handoffs.
- **Do not create empty placeholder files to satisfy a template.**
- **Do not create formal assets by splitting a previously generated master board.** Every delivered formal image must be an approved original, an allowed normalized layout of approved character views, a documented final packing of complete approved scene plates, or a directly generated final-purpose asset; intentional consolidated sheets may be directly generated for final use; `details` follows the one-call-first workflow, or uses matching approved plates and targeted supplements at useful resolution.
- Duplicate approved reference files into each group that needs them so every folder works independently.
- Keep internal folder and filenames short and extraction-safe.
- Never package `.writing`, `.tmp`, `.part`, partial downloads, hidden editor files, unfinished outputs, or empty placeholder assets.
- Build ZIP files atomically, test every member with CRC, compare ZIP relative paths/file count/SHA-256 contents to the validated directory, and run the validator against both the delivery directory and final ZIP.
- Use a fresh verified user-facing artifact when replacing a failed or stale attachment.

## Validation

Run:

```bash
python3 scripts/validate_storyboard_package.py /absolute/path/to/delivery \
  --zip /absolute/path/to/delivery.zip
```

Default validation is strict: require non-empty `分组状态` per group and `对白编号` / `对白衔接` per panel; silent panels explicitly use `无`. Only use `--allow-legacy` when intentionally checking old packages. All TXT reads use UTF-8 with BOM support. HUD asset checks use affirmative visual-shot/asset records, not negated HUD notes.

Automated validation is **necessary but not sufficient**. Before delivery, manually verify:

- Inspect every protagonist sheet visually at delivery resolution: each identity has complete front/side/back full-body coverage and its own enlarged front-facing face close-up on the same sheet; verify face/state consistency, readable detail, horizontal identity layout, complete bodies, and believable relative height. Missing, tiny, or inconsistent portraits fail delivery. For other-character sheets, apply the 1–2-identity optional-portrait / 3+-identity clarity-first rule without changing actual-shot view coverage. Automated filename/mapping checks cannot prove portrait presence or quality.

1. each storyboard is high-contrast and readable;
2. no recurring character was redesigned when an approved asset exists, and every reused asset matches the correct arc/entity/state/timeline;
3. all visible action-bearing characters/groups/creatures are covered by Chinese-labeled character sheets, including back-view crowds, with no more than four identities on any one sheet; every appearing established protagonist or selected shot protagonist has complete front/side/back coverage, and supporting identities have the views actually needed by this group and directly continuing action;
4. dead/departed named identities are not reused as current characters; type-reference assets are relabeled generically when appropriate;
5. no formal scene or prop asset was cropped from a storyboard/overview/contact sheet or from scene `main`/`reverse`;
6. every scene is the actual location shown in the storyboard;
7. scene files follow standard, compact multi-scene, or documented 九图合并 mode; packed sheets preserve every view required by their source mode, with complete mappings and 16:9 individual picture cells;
7a. every formal `main` / `reverse` is one full-frame environment view only — no collage, grid, labels, insets, thumbnails, multi-view layout, or presentation-board framing;
8. every reverse view is a genuine opposite-side view of the same space;
8a. no formal scene image reads as near-black-and-white, gray-washed, or effectively desaturated; the scene has a clear color script and readable cold/warm or accent-light logic;
8b. character-usable areas of the scene preserve plausible skin-tone and clothing-color readability under the established lighting;
8c. standard mode keeps `main`, `reverse`, and `details` of each scene consistent; compact mode preserves each listed scene's own established color and lighting logic across its labeled local views;
9. every detail composite follows one-call-first generation or direct reuse of compatible approved plates, with separate supplements only for unclear or structurally wrong essential areas;
10. every formal prop is a clear high-resolution production asset, not an icon/schematic/placeholder;
11. no blank or empty character/prop/scene asset is present;
12. no `reverse` image is a horizontal mirror/flip of `main`; spatial landmarks read correctly from the opposite side;
13. no formal file was produced by splitting/cropping a master asset board; character files may be clean normalized layouts of approved character views; scene/prop files retain their direct final-purpose lineage rules;
14. every `other_characters` sheet is a coherent production character board with unified background/scale/ground line, not a hard collage of source rectangles;
15. every multi-content character, prop, and scene-details image has deterministic Chinese content labels matching the TXT; every exactly-three-unit composite uses a readable non-vertical arrangement rather than one vertical stack of three;
16. every delivered prop is actually used in the storyboard and no unrelated source-reference prop remains;
17. the group contains no more than nine final upload images;
18. every storyboard panel contains only one shot/independent information unit; scan/flashback/analysis montages are split across panels rather than embedded as mini-frames;
19. the TXT contains the positive final-video colorization constraint and does not contain storyboard-monochrome restrictions;
20. every non-empty dialogue field names the speaker in Chinese and contains the approved Chinese spoken line, while silent panels use `对白：无`.
21. every finished SB folder represents one coherent task with the video generator set to 15 seconds, and its `对白规格` matches the 100-audible-character ceiling and regular 8-panel/6-panel or regular no-dialogue 9–10-panel structure, unless explicitly documented as an episode-ending short group;
22. a 10-panel task defaults to 6+4 sheets; only a documented final-stage 九图合并 storyboard layout may use one readable 10-panel sheet, preserving all shot records and order;
23. every HUD/UI shown in the storyboard is included in the prop audit, labeled, counted toward nine images, and does not replace any actually used physical prop;
24. every combat-state wide shot communicates necessary visible spatial relationships, objectives, and phase without forcing the full off-screen roster into frame; dead, consumed, departed, or inactive characters do not reappear;
25. every chronological group boundary has been reviewed previous-last versus next-first, and continuity is either directly matched or bridged by a motivated shot/explicit ellipsis;
26. every panel TXT contains `唯一角色数量锁定`; each named/stable unique identity is `×1` unless the script explicitly says otherwise, and no storyboard/video frame contains a clone, mirror duplicate, background duplicate, or residual full-body double;
27. every TXT contains non-empty `本组进入状态` and `本组退出状态` consistent with adjacent groups;
28. ZIP CRC passes.
29. the detailed shot list and storyboard pass the anti-padding audit: no action was mechanically split into start/middle/end or first/middle/last frames; every panel adds distinct narrative value and no group is padded with repeated progress states or held poses to satisfy an estimated duration.
30. every TXT contains a non-empty `主角判定`; when no established protagonist appears, one eligible shot protagonist is selected by meaningful panel frequency or non-frontal continuity need and has complete three-view coverage and a face close-up in an independent or permitted mixed sheet.
31. 核对 `视频文字约束`：成片字幕、标牌、UI/HUD、系统提示及拟声字允许中文，采用当前剧批准文案；参考资产标签不自动进入成片。
32. every TXT contains `武器轴线核对`; every aiming/firing panel keeps the muzzle line on the intended target side, clear of allies, and consistent across reverse angles.
33. recognizable supporting crowd identities are visually differentiated; medics, patients, soldiers, workers, and civilians are not repeated from one face/body design, and every clear action-bearing identity is covered by `other_characters`.
34. shot-scale and camera-angle progression serves rhythm and emotion; repeated same-scale/same-angle coverage, uncontrolled wide-shot dependence, and major impacts without readable reactions/results have been removed.
35. every character position is physically and tactically plausible relative to danger, cover, firing lanes, exits, obstacles, and intended movement.
36. dialogue-heavy groups specify visible performance and an active environmental/task/threat counterline; urgent scenes do not become static calm talking-head sequences.
37. every pursuit changes distance, obstacle, route choice, or tactical state and preserves understandable screen direction and geography.
38. every standard or compact `details` image covers only storyboard-used local areas, each listed with scene name, sheet number, and panel ID in `场景局部对应表`; local views are clean environment plates without people or transient action effects unless structurally inseparable.

39. every adjacent shot inside and across groups passes the camera visibility and action handoff audit; world-space positions do not silently change when the camera reverses.
40. every approved source dialogue line maps to a shot, continuation, or explicit user-approved change; off-screen voice is distinguished from visible speaking.
41. any first/end-frame pair is physically reachable with stable identity, support contacts, held props, injury side, and fixed architecture; critical contact anatomy has been inspected.
42. the requested delivery scope is respected; partial deliverables are not rejected merely for lacking a full production package.

If any applicable item fails, repair that deliverable before calling it complete. The package validator checks full SD2 packages only; partial deliverables require the matching manual checks in production-continuity-gates.md.

## User Corrections

Treat the user's latest correction as a durable production rule when phrased as a standard. Apply it to subsequent groups and update this skill when explicitly requested. Keep episode-specific plot facts outside the skill unless the user identifies them as permanent series canon.

### SD2 prompt file standard

`SD2_prompt.txt` is a separate, copy-ready model prompt. For each shot keep only: `分镜编号`, `景别`, `机位/角度` (and a short physical camera-space note only when essential), `人物数量限制`, `人物位置`, `动作`, `运镜`, `场景/环境`, `对白`, `声音/音效`, and short shot-specific continuity/model restrictions. Preserve actual approved Chinese spoken dialogue, but **do not include dialogue IDs or archival mapping metadata**.

Do **not** copy these production-record fields into `SD2_prompt.txt`: `源镜号`, `原稿剪辑参考`, `对白编号`, `对白衔接`, `中文参考`, `对白保全核对`, `镜头节奏核对`, `空间合理性核对`, `群像差异化核对`, `追击节奏核对`, `人物资产分表`, `主角清单`, `主角资产映射`, `场景局部对应表`, `资产清单`, ZIP/CRC notes, or long packaging prohibitions. Do not repeat group-wide constraints inside every shot.

### Structured protagonist coverage and cross-file checks

In the production TXT record `主角清单` and `主角资产映射`, one `- exact_filename.png：主角姓名；主角姓名` line per protagonist-bearing file. Bind only protagonist names here, exactly once each. A `protagonist_with_support` file binds exactly one protagonist; record its one supporting identity separately under `混合人物资产映射` as `- exact_filename.png：主角姓名；配角姓名`. Record both roles and every actual view in 人物资产分表, and do not duplicate the support in other_characters. Pure protagonist sheets cover one or two protagonists; no fixed pairing is forced on valid approved independent assets. Check identity, actual views and role correspondence manually.

Both TXT files must preserve the same unique shot IDs and chronological order, visible quantity locks, Chinese speaker names, and approved Chinese dialogue fragments per shot (or explicitly approved foreign-language dialogue). Normalize only harmless field formatting; never discard words, punctuation, or repeat a continued line. Use full group-prefixed shot IDs when possible. `SD2_prompt.txt` must include group-level `视频上色约束` and `视频文字约束` once: the monochrome board controls shots/composition/action, all final frames use delivered color assets with no black-and-white/grayscale/line-art frames; final visible text allows Chinese and follows approved project copy. These are model instructions, not archival metadata. Automated checks validate the declared mapping and text correspondence; manually inspect turnaround completeness, horizontal layout, real height, readability, and correspondence to the source.

SD2逐镜限制字段推荐统一为 `本镜必要限制`（无特有限制时写无）；兼容等义的 `连续性限制`。成片公共约束可以使用“禁止”或“不出现”等明确禁止表达，不因等义措辞误报。
