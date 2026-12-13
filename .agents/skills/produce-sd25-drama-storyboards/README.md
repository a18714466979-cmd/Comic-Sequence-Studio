# AI 漫剧故事板制片流程 · Seedance 2.5 v1.0.27

[下载独立 ZIP](../../../downloads/produce-sd25-drama-storyboards.zip) · [SKILL.md](SKILL.md) · [更新日志](../../../CHANGELOG.md) · [English](#english)

适用于 Seedance 2.5 的英文对白漫剧。可从批准的详细分镜、现有资产或需要复查的组开始。桌面版和 Seedance 2.0 有各自的使用说明。

## 开始使用

1. 下载并解压 ZIP，保留 `produce-sd25-drama-storyboards` 文件夹及内部结构。在支持本地 Skill 的客户端导入该目录。
2. 提供批准的分镜版本、英文对白、角色与场景参考图、前后组交接。指定本次需要审稿、做线稿、写提示词还是交付完整组。
3. 先核源 ID、实际发声词数、批准切点和图数。标准档默认生效，已选减两格试拍档的项目沿用试拍档。反应格计入总数。

| 每组英文发声词数 | 标准档有效格 | 减两格试拍档 |
| --- | ---: | ---: |
| 0 | 20 | 18 |
| 1–20 | 18 | 16 |
| 21–50 | 16 | 14 |
| 51–80 | 12 | 10 |
| 81–100 | 9 | 7 |
| 101–130 | 6 | 4 |

## 怎样写连续跟镜

例如原分镜规定 01–06 连续、07 独立、08–16 连续。16 个有效格共 3 个摄影镜头，只在 06→07、07→08 两处硬切，整组一次提交。翻页不打断跟镜。

跨页范围标题示例为 `分镜编号：04–06｜@图1 镜号04 → @图2 镜号05–06｜同一镜连续拍`。整条共用一套十栏、一条运镜路径和一次首尾状态。人物、动作与表演、对白、彩色参考分别按两位格号逐拍写。特效跟随对应动作。普通跟拍按独立镜头处理。

## 提交与复核

完整组按 `SD2.5_提示词.txt` 上传清单的实际顺序添加参考图，使用该文件中的提交词。`制作记录.txt` 留作核对。每组最多 30 张参考图，每张最多 8 MB，提示词最多 10,000 字符。共用场景模式须经批准。

本地命令在解压后的 Skill 目录运行。建议 Python 3.11 或更新版本，验包需要 Pillow。把示例路径换成实际制作目录和 ZIP 路径。

~~~bash
python3 -m pip install Pillow
python3 scripts/validate_storyboard_package.py /path/to/delivery --zip /path/to/delivery.zip --tier standard
~~~

减档改用 `--tier reduced`，批准的普通七栏加 `--seven-fields`，复查 v1.0.26 加 `--review-1026`。程序校验覆盖范围、结构、引用和文件完整性。仍需对照源稿看图，并在有成片时核对运镜、动作、声画与口型。

[制作与资产](references/workflow-standard.md) · [动作与对白](references/production-continuity-gates.md) · [提示词及交付模板](references/package-template.md)

## English

Download and extract the standalone Skill. Keep the folder intact and import it into a compatible client. Provide approved shot IDs, English dialogue, visual references and the neighboring shots. The instructions and templates are in Chinese.

Choose the standard or approved reduced tier in the table above. Each group allows up to 130 spoken words. Count one speaker’s uninterrupted delivery across sentence and panel boundaries. At 12 words, plan a meaningful visual change or document why the performance needs to stay on screen. Split a two-speaker shot above 15 words.

Keep every approved cut. For example, panels 01–06 in one take, 07 as a separate shot and 08–16 in another take give 16 panels, three camera shots and two cuts in one submission. Use the command above to validate the delivery folder and ZIP. Review the actual images and footage separately.
