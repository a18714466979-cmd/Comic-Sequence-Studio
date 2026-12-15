# 漫剧镜序制片台 · Comic Sequence Studio

面向 **字节跳动 Seedance 2.0** 的 Windows / macOS 漫剧工具台。把一集定稿带进来，拆成分镜和故事板组，复用角色、场景和道具，最后交付每组的参考图与视频提示词。已有分镜、图片或交付 ZIP 时，可以直接从对应工序开始。

> **持续更新中**　部分功能和操作方式会随版本调整。使用 Seedance 2.5 请看 [SD2.5 独立 Skill][sd25-guide]。按成片对白语言选择 [Seedance 2.0 中文对白漫剧 skill][zh-storyboard-guide] 或 [Seedance 2.0 英文对白漫剧 skill][en-storyboard-guide]，查看从分镜到制作包的详细流程。（喜欢的话，欢迎给仓库点个 Star ⭐）
>
> **桌面版 · API 接入**　AI 拆镜、图片审核和生图功能需要在「API 接入」中配置对应的模型服务。
>
> **直接在对话里制作**　按所选模型的 Skill 指南，打开 [ChatGPT Work](https://chatgpt.com/) 或 [豆包工作](https://www.doubao.com/work)。在 ChatGPT Work 输入 `@` 选择已加载的 Skill。在豆包工作可尝试导入本地 Skill，也可把指南、剧本和参考图发到任务里，分步完成分镜和生图。
>
> **豆包生图 · Seedream 5.5**　豆包 App 或网页版可在「图像生成」里选择该模型，豆包工作可在「技能」里查找，入口以客户端显示为准。先确认分镜和参考图，再按组生成故事板或补资产，出图后逐格核对人物、机位和道具。[字节跳动官方说明](https://seed.bytedance.com/zh/blog/more-realistic-images-more-stable-editing-across-100-rounds-introducing-seedream-5-5?view_from=content_recommend)

**[Windows x64 EXE][win-exe] · [Mac Apple 芯片 DMG][mac-arm] · [Mac Intel DMG][mac-intel]**

[v2.9.1 全部下载与发布说明][release] · [Windows ZIP][trial] · [操作指南][guide] · [Seedance 2.0 电商信息流视频复制 skill 教程][ecommerce-guide] · [Skill 更新日志][changes] · [桌面版更新日志][desktop-changes] · [漫剧工具台源码][source] · [English](#english)

## 四个 Skill 下载

| Skill | 独立下载包 | 使用说明 |
| --- | --- | --- |
| Seedance 2.5 英文对白漫剧 **v1.0.27** | [下载 SD2.5 Skill ZIP](downloads/produce-sd25-drama-storyboards.zip) | [SD2.5 使用说明][sd25-guide] |
| Seedance 2.0 中文对白漫剧 skill **v14.8.12** | [下载 Seedance 2.0 中文对白漫剧 skill ZIP](downloads/chinese-dialogue-motion-comic-skill.zip) | [中文对白版说明][zh-storyboard-guide] |
| Seedance 2.0 英文对白漫剧 skill **v14.10.8** | [下载 Seedance 2.0 英文对白漫剧 skill ZIP](downloads/english-dialogue-motion-comic-skill.zip) | [英文对白版说明][en-storyboard-guide] |
| Seedance 2.0 电商信息流视频复制 skill | [下载 Seedance 2.0 电商信息流视频复制 skill ZIP](downloads/ecommerce-feed-video-copy-skill.zip) | [Seedance 2.0 电商视频复制说明][ecommerce-guide] |

每个 ZIP 包含独立的 Skill 文件夹、`SKILL.md` 和该流程所需的参考资料及脚本。下载后解压，按所用客户端的 Skill 导入方式使用；客户端功能以实际提供的入口为准。

### Seedance 2.5 独立流程

使用批准的英文对白，每组最多 130 词。普通跟拍仍按独立镜头写。原分镜指定跨格一镜到底时，整条共用一套十栏，逐格保留动作和对白。详见 [分组、连续跟镜与校验示例][sd25-guide]。下方 15 秒设置仅适用于 Seedance 2.0。

### 中英文对白版怎样选择（Seedance 2.0）

按成片的**实际对白语言**选择。使用这两个 Skill 制作视频时，每组在视频生成界面选择 **15 秒**。这是提交设置，不是剪辑时长或对白能否播完的保证。

| 规划项 | Seedance 2.0 中文对白漫剧 skill **v14.8.12** | Seedance 2.0 英文对白漫剧 skill **v14.10.8** |
| --- | --- | --- |
| 每组实际发声上限 | 80 字（含 80）；对白、旁白、画外声和内心 OS 均计入 | 60 个英文词（含 60）；对白、旁白、画外声和无线电均计入 |
| 1–2 句短对白 | 常规组 8 镜 | 常规组 8 镜 |
| 3 句及以上，或长对白／表演型对白 | 常规组 6 镜 | 常规组 6 镜 |
| 无对白纯打斗 | 9–12 镜 | 9–12 镜 |
| 其他无对白 | 常规组 9–10 镜 | 常规组 9–10 镜 |
| 完整组最低格数（含尾组） | 6 个有效格 | 6 个有效格 |

长对白把已批准的语音连续分配到说话镜、听者反应或交代站位的有效全景。中文超限按自然语义顺延；英文把放不下的下一整句移至下一组，单句超过 60 词须先确认调整。不得重说、删词、加速或用空镜凑数。

**Seedance 2.0 独立 Skill 更新。** 两版逐镜逐人交代站位、状态与可见情绪。中文版按实际文件名写上传顺序和逐镜局部引用，图像验收逐张记录实际尺寸及 100% 看图结果。本次补上 `@图` 文件名、故事板顺序与逐镜净板绑定校验，并统一模板，避免同一状态重复写。桌面 v2.9.1 安装包和其他工作流不变。

## 第一次打开

| 你的电脑 | 下载后怎样启动 |
| --- | --- |
| Windows x64 | 双击 EXE 完成安装，在「开始」菜单打开 **Comic Sequence Studio**。此版安装程序没有发布者数字签名。 |
| Mac（Apple 芯片） | 下载 Apple 芯片版 DMG，双击打开，把应用拖入「应用程序」，再从「应用程序」启动。 |
| Mac（Intel 处理器） | 下载 Intel 版 DMG，使用相同的拖入安装方式。 |
| Windows 原版 ZIP | 解压 `Comic-Sequence-Studio-Windows.zip`，安装带 Tcl/Tk 和 pip 的 Python 3.13。首次运行 `Comic-Sequence-Studio-Setup.bat` 安装依赖。以后双击 `Comic-Sequence-Studio.bat` 启动。 |

EXE 与两种 DMG 均自带 Python 运行环境。要确认 Mac 型号，点「 → 关于本机」，看到 Apple M 系列芯片选 Apple 芯片版，看到 Intel 处理器选 Intel 版。此版 Mac 应用采用 ad hoc 签名，未经 Apple 公证。若首次打开受到系统拦截，可查阅 [Apple 的安全打开说明](https://support.apple.com/zh-cn/102445)。

有 TXT 或 Markdown 剧本，点「新建项目」并导入原稿。有保存过的 `.cfproject`，点「继续已有项目」。手头是交付压缩包，点「验收已有 ZIP」。想先体验，打开「使用教程 → 从已有分镜练习」。

本页所在的 `main` 分支保留了早期校验器源码。完整的桌面漫剧工具台源码在 [codex/chinese-production][source]。Windows 与 Mac 桌面版均固定为 **v2.9.1**。[下载该版本的安装包和原版 ZIP][release]

## 五个工作区

| 入口 | 可以完成什么 |
| --- | --- |
| **故事板制作** | 写剧本、拆分镜、分析资产，将已选稿件和镜头直接交给下一步。按场景、人物和道具查看大图，制作资产图、故事板和净板，编写 Seedance 2.0 提示词，导出单组 ZIP。「批量制作中心」按集导入定稿、追踪原文到镜头、复用批准资产、处理候选、核对跨组交接，最后导出整集或多集。 |
| **电商信息流视频复刻** | 导入本地参考视频，检查候选切点和分镜，登记自己的产品名称及图片，重建所需资产，输出竖屏 9:16 故事板、分镜说明、Seedance 2.0 提示词和交付 ZIP。 |
| **检查验收** | 查看实际图像、像素尺寸、比例和文件大小，检查 ZIP 成员、CRC 和 SHA-256。并排检查故事板、净板、对白及相邻组的首尾镜，回到原项目返修。 |
| **API 接入** | 文本创作、图片审核、图片生成分别选择服务和模型。同一服务可以承担多种任务，所选模型须支持对应输入和输出。预览材料并确认发送后，才会调用所配置的服务。 |
| **使用教程** | 中英文共用 38 个详细主题，各有一套可放大的界面截图。可从剧本、已有分镜、电商视频、多集项目或交付返修五种离线练习开始，在工具里点「本页帮助」后可返回原任务。 |

要设计多人表演，可从「故事板制作 → 人物动作编排 → 对话与站位」查看双人中景、过肩正反打和三人站位的俯视图与镜头图。另有 53 张动作卡、23 套服装参考，以及带独立人物关键帧、定时道具交接和最长 5 秒预演的内置 3D 导演台。Windows 使用导演台需要 Edge WebView2 Runtime。Mac 上的导演台使用系统默认浏览器，打开随软件提供的本机页面。

## 制作规则怎样减少返工

- **按项目选择英文或中文影片制作。** 界面语言可以独立切换。英文规则 v14.10.5 和中文规则 v14.8.9 分别处理对白、分组和机位。英文导出的逐镜提示词绑定到具体 PNG 和板格，保留批准英文对白。中文按每组最多 100 个实际发声字符规划。
- **生图前检查可判断的错误。** 相邻独立镜头在英文流程中须改变景别或角度，在中文流程中须改变景别。预检根据登记的镜头字段检查同页、跨页和连续组的交界。九图预算、对白与两份 TXT、素材版本及格号也可提前核对。桌面安装包内含中英文正式交付的校验脚本。
- **逐格核对画面后再打包。** 景别警告依据已填镜头字段。实际机位、人物身份、动作接续和画面质量需要看图确认。这个流程针对可预防的返工，尚无实测的试生成降幅。素材和提示词最终提交到字节跳动 Seedance 2.0 服务生成成片。其他视频模型的输入限制和提示词格式可能不同。

## 待更新的制作流程

| 计划中的独立流程 | 当前状态 |
| --- | --- |
| MAGI 2 制作流程 | 尚未上线 |
| HappyWan 制作流程 | 尚未上线 |

## v2.9.1 的验收范围

| 安装包 | 已验证的使用路径 |
| --- | --- |
| [Windows x64 EXE][installer-win-job] | 在不依赖系统 Python 的环境里安装，从安装目录启动漫剧工具台，验证内置 FFmpeg、六个中英文样例交付包和 3D 导演台的原生 WebView 通信，最后卸载。 |
| [macOS 15 · Apple 芯片和 Intel][installer-mac-run] | 在两种架构上分别挂载 DMG、安装并启动应用。用内置 FFmpeg 解码电商练习视频并识别切点，验证中英文各自的单组、双组和返修 ZIP，并在 Chrome 中打开本机导演台、完成通信并关闭。 |

**原版 Windows ZIP**

v2.9.1 在 Windows 上运行了 353 项自动化测试，全部通过。随后在解压安装的试用包中验证了桌面操作，并用随包的中英文校验器分别重新打开单组、相邻双组和局部返修 ZIP。英文样例三个包各有 9、18、9 镜，中文样例各有 10、19、10 镜。每个包均检查 CRC 和 SHA-256，返修样图还核对了编辑框以外的像素。这次自动化验收覆盖桌面操作和样例交付。成片的动态、口型和音频质量需在实际项目中单独复核。[查看 Windows 验证步骤][windows-job]

原版 Windows ZIP 的 SHA-256 为 `00f4a956feef4796d3c2f9371e973a1bef2cf7a1ca72dccbcce422578ed24a70`。

## English

### Download the skills

- [Seedance 2.5 storyboard Skill v1.0.27 ZIP](downloads/produce-sd25-drama-storyboards.zip) · [Guide][sd25-guide] · English dialogue, up to 130 spoken words per group
- [Seedance 2.0 Chinese-dialogue motion comic skill ZIP](downloads/chinese-dialogue-motion-comic-skill.zip) · [Guide][zh-storyboard-guide]
- [Seedance 2.0 English-dialogue motion comic skill ZIP](downloads/english-dialogue-motion-comic-skill.zip) · [Guide][en-storyboard-guide]
- [Seedance 2.0 E-commerce feed video copying skill ZIP](downloads/ecommerce-feed-video-copy-skill.zip) · [Guide][ecommerce-guide]

The standalone Seedance 2.0 packages are **Chinese v14.8.12** and **English v14.10.8**. Both use 8 panels for one or two short lines, 6 for longer/performance-heavy dialogue, 9–12 for silent fights, and 9–10 for other silent material. Every complete group has at least 6 meaningful panels. The Chinese cap is 80 spoken characters; English stays at 60 spoken words. Select **15 seconds** per group in the generator; this is a submission setting, not the edit runtime. Strict checks now enforce upload filenames, board order and shot-to-plate bindings. See the [standalone Skill changelog][changes].


**Comic Sequence Studio** is a Windows and macOS workbench for preparing and reviewing storyboard deliveries for ByteDance Seedance 2.0. Start with an approved script, carry shots and references into the next stage, or open existing local work. The output is a group, episode or series ZIP for production.

> **In active development.** Features and workflows may change between releases. For Seedance 2.5, use the [SD2.5 Skill][sd25-guide]. Choose the [Seedance 2.0 Chinese-dialogue motion comic skill][zh-storyboard-guide] or the [Seedance 2.0 English-dialogue motion comic skill][en-storyboard-guide] based on the language of the dialogue. Each guide covers shot breakdown through package delivery. (If you like the project, please give the repository a star.)
>
> **Desktop app · API setup.** Configure the model services under **API Connections** for AI shot breakdown, image review, and image generation.
>
> **Work in a chat.** Follow the guide for your chosen model in [ChatGPT Work](https://chatgpt.com/) or [Doubao Work](https://www.doubao.com/work). In ChatGPT Work, use `@` to select a Skill available in your workspace. In Doubao Work, try importing the local Skill, or provide the guide, script, and reference images and work through the shot breakdown and image generation step by step.
>
> **Doubao image generation · Seedream 5.5.** Look for the model under Image Generation in Doubao or Skills in Doubao Work, where available. Approve the shot list and reference images first, then generate the boards or fill asset gaps by group. Check characters, camera angles, and props panel by panel. [Official announcement (Chinese)](https://seed.bytedance.com/zh/blog/more-realistic-images-more-stable-editing-across-100-rounds-introducing-seedream-5-5?view_from=content_recommend)

**[Windows x64 EXE][win-exe] · [Mac DMG for Apple silicon][mac-arm] · [Mac DMG for Intel][mac-intel]**

[All v2.9.1 downloads and release notes][release] · [Original Windows ZIP][trial] · [User guide][guide] · [Seedance 2.0 E-commerce recreation guide][ecommerce-guide] · [Changelog][changes] · [Workbench source][source]

1. Choose the download for your computer. On Windows x64, run the EXE installer and open **Comic Sequence Studio** from the Start menu. This installer has no publisher signature. On Mac, choose **Apple menu → About This Mac** to check the chip, open the matching DMG and drag the app into **Applications**. The EXE and both DMGs include Python. On Mac, the Director Desk opens a bundled local page in the default browser. The Mac app is ad hoc signed and has not been notarized by Apple. If macOS blocks the first launch, see [Apple’s guide to opening downloaded apps](https://support.apple.com/en-us/102445).

   If you use the original Windows ZIP, extract it, install Python 3.13 with Tcl/Tk and pip, run `Comic-Sequence-Studio-Setup.bat` once, then use `Comic-Sequence-Studio.bat` to launch.
2. Choose **New project** for a text or Markdown script, **Resume saved project** for a `.cfproject`, or **Validate an existing ZIP** for a delivery. **Tutorial** includes five offline exercises and 38 illustrated topics in each interface language.
3. **Storyboard production** connects script, shots, assets, wardrobe, action blocking, boards, clean plates, Seedance 2.0 prompts and delivery. Its batch center tracks script coverage and handoffs across groups and episodes. **E-commerce video recreation** starts with a local video and your product photos and produces vertical storyboard groups. **Inspection and validation** checks images and archives and supports side-by-side visual review. **API connections** configures text, vision and image-generation models separately.

English and Chinese film workflows use separate dialogue, framing and delivery rules. The desktop installers bundle their own workflow validator versions; the standalone Skill upgrades on this page are separate. Adjacent independent shots must change size or angle in the English workflow and change shot size in the Chinese workflow. Preflight checks within a page, across pages and at boundaries between consecutive groups. Checks use the recorded shot fields. Composition, identity and continuity require review of the actual frames. Submit the exported material to Seedance 2.0 for final rendering.

The [Windows x64 installer check][installer-win-job] installed, launched and uninstalled the application without relying on a system Python installation. The installed app decoded the sample video with FFmpeg, verified six English and Chinese delivery ZIPs, and connected to the Director Desk inside its native WebView. The [macOS 15 checks][installer-mac-run] mounted each DMG and installed and launched the application on Apple silicon and Intel. Both builds used FFmpeg to decode the sample video and find cuts, checked single-group, two-group and repair ZIPs in both languages, and opened and closed the local Director Desk after a successful connection in Chrome.

For the original Windows ZIP, the Windows job passed all 353 automated tests, installed the desktop package, exercised the desktop and reopened six sample delivery ZIPs with the bundled validators. It verified archive CRC and SHA-256 and checked pixels outside the edit box in the image-repair samples. Review motion, lip sync and audio quality separately on your final video. [View the Windows job][windows-job] The desktop source is on [codex/chinese-production][source]. The default branch contains the original validator. The Windows and macOS desktop builds are pinned to **v2.9.1**. [Download the desktop packages][release]

### Planned workflows

| Independent production workflow | Status |
| --- | --- |
| MAGI 2 | Unreleased |
| HappyWan | Unreleased |

[installer-win-job]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/actions/runs/46141045977/job/140966872648
[installer-mac-run]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/actions/runs/46141577610
[win-exe]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/releases/download/v2.9.1/Comic-Sequence-Studio-2.9.1-Windows-x64-Setup.exe
[mac-arm]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/releases/download/v2.9.1/Comic-Sequence-Studio-2.9.1-macOS-arm64.dmg
[mac-intel]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/releases/download/v2.9.1/Comic-Sequence-Studio-2.9.1-macOS-x86_64.dmg
[trial]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/releases/download/v2.9.1/Comic-Sequence-Studio-Windows.zip
[release]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/releases/tag/v2.9.1
[run]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/actions/runs/46137217538
[windows-job]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/actions/runs/46137217538/job/140955258699
[guide]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/codex/chinese-production/WINDOWS-TRYOUT.md
[sd25-guide]: .agents/skills/produce-sd25-drama-storyboards/README.md
[zh-storyboard-guide]: .agents/skills/chinese-dialogue-motion-comic-skill/README.md
[en-storyboard-guide]: .agents/skills/english-dialogue-motion-comic-skill/README.md
[ecommerce-guide]: .agents/skills/ecommerce-feed-video-copy-skill/README.md
[changes]: CHANGELOG.md
[desktop-changes]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/blob/codex/chinese-production/CHANGELOG.md
[source]: https://github.com/a18714466979-cmd/Comic-Sequence-Studio/tree/codex/chinese-production
