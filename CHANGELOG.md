# 独立 Skill 更新日志 · Standalone Skill Changelog

桌面版历史见[桌面版更新日志](https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/codex/chinese-production/CHANGELOG.md)；本页记录独立 Skill，不代表桌面安装包升级。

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
