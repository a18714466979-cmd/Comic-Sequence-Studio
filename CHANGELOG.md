# 独立 Skill 更新日志 · Standalone Skill Changelog

桌面版历史见[桌面版更新日志](https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/codex/chinese-production/CHANGELOG.md)；本页记录独立 Skill，不代表桌面安装包升级。

## 2026-12-13 · Seedance 2.5 独立 Skill v1.0.27

[下载 SD2.5 ZIP](downloads/produce-sd25-drama-storyboards.zip) · [使用说明](.agents/skills/produce-sd25-drama-storyboards/README.md) · [查看规则](.agents/skills/produce-sd25-drama-storyboards/SKILL.md)

本仓库首次发布 SD2.5 独立流程。以下为 v1.0.26 到 v1.0.27 的变化。

- 普通镜含普通跟拍沿用十栏，兼容已批准的普通七栏。只有原定跨格一镜到底才用一个范围标题和一套十栏，按格映射可见人物、动作与表演、对白和彩色参考。翻页、换焦、换跟不自动切镜。
- 普通镜一镜一个主要信息，连续段一格一个关键变化。保全同一因果的触发、动作、接触和结果，新增镜头仍需确认。
- 同一人连续发言跨句、跨格累计。满 12 个英文词安排有效画面变化，持续看说话人须记录表演依据。双人同一摄影镜头合计超过 15 词须拆开，未超仍检查单人门槛和 720P 辨识度。
- 短对白也可随动作提前接画，原人画外续完尾词，听者在原声中闭口反应，不重念、不为反应另加两格。
- 故事板提供机位、构图、人物、空间、动作、受力和特效范围，正式彩色资产确定外观。禁止直接给线稿上色。共用场景只在上传清单引用图号。
- 分开统计有效格、摄影镜头、真实切点和提交次数。独立镜头与连续段每个拍点均按顺序演完，整组一次生成。
- 后续可见的持续破坏须有对应损伤参考，跨组核实际尾画。复用合格图，只补受影响角度，后态不得提前引用。
- 校验器展开两份 TXT 的范围并按格核对源 ID 映射、页号、人数、对白、引用与切点。旧版 v1.0.26 制作包可用 `--review-1026` 复查。

**English summary** — The standalone SD2.5 Skill now supports mixed single shots and multi-panel takes, speech-aware cutaways, persistent damage references and panel-by-panel validation of both text files. Seedance 2.0, the desktop app and the e-commerce Skill are unchanged.

## 2026-12-08 · Seedance 2.0 绑图与模板修订

[中文对白 v14.8.12](downloads/chinese-dialogue-motion-comic-skill.zip) · [英文对白 v14.10.8](downloads/english-dialogue-motion-comic-skill.zip)

- 严格核验 `@图` 的连续编号、实际文件名、故事板顺序及逐镜净板引用。不再放行缺清单、错图或错局部；旧制作包可显式用 `--allow-legacy` 复验。
- 中文：集中分组规则，统一 8 格示例，补齐实际图像验收字段；辅助标记禁令在模型提示词中只写一次。
- 两版：逐人开镜状态和镜内变化分开写。英文仅标准 8 格的短对白容量拆组可以在符合条件时用 6–7 格；长对白仍是 6 格。
- 80 字／60 词、至少 6 个有效格、原有 15 秒提交设置不变。桌面 v2.9.1、Seedance 2.5 和电商 Skill 未改。

**English summary:** Adds strict upload/file/board-order and shot-plate validation, aligns the Chinese template, and separates opening cast state from within-shot changes. The English 6–7-panel capacity exception is limited to qualifying 8-panel short-dialogue groups.

## 2026-12-08 · Seedance 2.0

[中文对白 v14.8.11](downloads/chinese-dialogue-motion-comic-skill.zip) · [英文对白 v14.10.7](downloads/english-dialogue-motion-comic-skill.zip)

- 中文版：每组发声上限从 100 字降为 80 字；无对白纯打斗改为 9–12 格，其他无对白仍为 9–10 格。
- 中文版：按实际文件名列 `@图N` 上传顺序，逐镜引用实际场景局部；按实际分辨率和 100% 看图结果逐张做图像验收。中文对白及成片用字规则不变。
- 两版：多人镜头逐人记录位置、状态和可见情绪；新制完整组至少 6 个有效格。长对白可跨听者反应和交代空间的全景连续播出，不重复或改写批准台词。
- 英文版：保持 60 个发声英文词上限和按完整句拆组规则。两版的 15 秒生成界面设置不变，不等同于实际剪辑时长。
- 以上仅替换仓库当前两份独立下载包；桌面 v2.9.1、Seedance 2.5 和电商 Skill 未改。

### English summary

- Chinese cap: 80 spoken characters; silent fights: 9–12 panels. Chinese prompts now list actual upload filenames and bind a scene plate per shot. Image review records per-file dimensions and findings at 100%.
- Both editions specify each visible person’s position, state and visible emotion, and require at least six meaningful panels per complete group. Use meaningful cutaways during continuous speech without repeating dialogue.
- The English cap remains 60 spoken words. The 15-second generation UI setting and desktop installers are unchanged.
