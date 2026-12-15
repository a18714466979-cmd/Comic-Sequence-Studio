# Seedance 2.0 英文对白漫剧 skill | Seedance 2.0 English-dialogue Motion Comic Skill

[简体中文](#简体中文) · [English](#english) · [Skill v14.10.8](SKILL.md)

[下载 Seedance 2.0 英文对白漫剧 skill ZIP](../../../downloads/english-dialogue-motion-comic-skill.zip)

[Seedance 2.0 更新日志 / Changelog](https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/main/CHANGELOG.md)

## 简体中文

本 Skill 适用于英文对白的漫剧制作。按批准稿拆镜、分组和锁定参考资产，生成 16:9 线稿故事板，再对照实图审核。生产记录保留批准的英文原台词。完整制作包按组交付两份 TXT。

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

生视频前逐格检查构图、机位、表演、人物身份、英文对白和跨组衔接。有问题先修对应格，沿用已批准的参考资产。这样可以减少可预防的重复生成，制作目标是**成片一次通过（免抽卡）**。逐格审核可以覆盖 **100% 的故事板格子**，实际成片的首次通过率以验收结果为准。

### 在字节跳动 Seedance 2.0 中使用组包

解压制作包，打开本组 `SD2_prompt.txt`。按照文件开头的 `@图1`、`@图2` 顺序上传本组图片，再复制整份提示词。在支持按上传顺序识别 `@图N` 的视频入口，各张图的引用已经写好，可直接粘贴使用，无需逐张重新绑定。英文版保持 60 个发声英文词上限；每组一张故事板，放不下的下一整句移至下一组。 多人镜头逐人写位置、状态和可见情绪；验收逐张记录实际图像尺寸和 100% 查看结果。

新版会核对 `@图` 序号、实际文件名、故事板顺序以及逐镜净板引用。逐镜场景行按 `@图N | 局部名或号 | 地点` 填，与生产 TXT 中的同镜号一致。旧包仅在明确使用 `--allow-legacy` 复验时沿用旧校验口径。

## English

Use this skill for motion comics with approved English dialogue. Break down the script, group the shots, lock the references, and review the actual 16:9 line-art storyboard pages. A complete production group includes a production record and a separate prompt for ByteDance Seedance 2.0.

### Reduce repeated generations

Review framing, camera placement, performances, character identities, approved English lines, and continuity before generating video. Repair any affected panels and reuse approved references. This can reduce preventable retries. The production goal is to **pass on the first render (zero rerolls)**. The review can cover **100% of the storyboard panels**. Measure the final video's first-pass rate from actual review results.

### Use the group package in Seedance 2.0

Select **15 seconds** per group in the generation interface. This is a submission setting, not a target runtime for editing or a guarantee that all dialogue will fit.

Unzip the delivery and open the group's `SD2_prompt.txt`. Upload the images in the `@图1`, `@图2`, and subsequent order shown at the top, then paste the entire prompt. In video interfaces that resolve `@图N` by upload order, the references are already written and require no manual rebinding. The English cap remains 60 spoken words. Each group uses one storyboard sheet; move the next full sentence to the next group if it would exceed the cap. In multi-person shots, specify each visible person’s position, state and visible emotion. Inspect every image at 100% and record its actual dimensions and findings.

Strict validation checks the numbered upload list against the actual files, board order, and each shot’s scene-plate binding. Use `@图N | plate label | location` in the scene line. Use `--allow-legacy` only when checking a historical package.
