---
name: copy-ecommerce-reference-videos
description: Copy ecommerce advertisements, product demonstrations, social-commerce clips, and other commercial reference videos into detailed source-faithful shot breakdowns, high-definition color 9:16 composite storyboard groups, redesigned one-person-per-sheet character turnarounds, product-gated asset plans, Chinese-field production notes, and validated delivery packages. Use when the user asks to 复制电商视频, 复刻带货视频, 按参考广告做故事板, 拆解产品短视频, 保留原视频对白与表演, 生成电商视频资产, or continue the established ecommerce reference-video copying workflow.
---

# Copy Ecommerce Reference Videos

Turn an ecommerce reference video into independently usable storyboard groups and their supporting assets. Preserve source-video content, product identity, performance, dialogue, and continuity while giving the video model unambiguous visual instructions.

## Required Workflow

Follow this order. Do not skip directly from script to image generation.

1. Inspect the script or reference video, existing references, prior groups, and user corrections.
2. Run the product-asset gate below. If a featured or advertised product appears and the user has not supplied its asset images, stop the turn and ask for them before doing any further production work.
3. Rewrite the material as a detailed shot list. Use flexible suffixes such as `01A`, `01B`, `01C`; never force exactly four shots. When copying a reference video, preserve the original spoken language and wording, exaggerated facial expressions, their intended meaning, and the speaking emotion or delivery of each line.
4. Lock scenes, screen direction, character positions, costume and damage states, lighting, and reusable props.
5. Divide the shots into video-model storyboard groups according to capacity and dramatic continuity.
6. Audit assets only after the detailed shot list is stable.
7. Reuse supplied assets; create only missing assets that are recurring or continuity-critical.
8. Generate or assemble each group’s single composite storyboard sheet, individual character sheets, prop sheet, and scene sheets.
9. Write the authoritative per-group TXT shot specification.
10. Add exact labels and panel IDs deterministically after image generation when needed.
11. Validate the output, inspect representative images, then package the groups.

Read [workflow-standard.md](references/workflow-standard.md) before designing shots or images. Read [package-template.md](references/package-template.md) before creating folders, filenames, or TXT files.

## Grouping Rules

- Limit every storyboard group to at most 15 seconds of source timeline.
- Treat every scene change as a hard group boundary. If a scene ends after 8 seconds, end that storyboard at 8 seconds and start the next scene in a new storyboard group; never fill the remaining allowance with shots from the next scene.
- Allow at most 10 panels for an action-only sequence without dialogue. All panels in the group must still be combined on one storyboard sheet. If they cannot remain legible, split the material into two storyboard groups rather than exporting multiple storyboard images for one group.
- Allow at most 6 panels when the group contains a two-person dialogue exchange.
- Split at a scene change, dialogue turn that needs its own performance, major reveal, or coherent action boundary.
- Apply the strictest limit first: scene boundary, 15-second duration, then panel capacity.
- Keep one group independently usable by the video model. Duplicate shared reference assets into the group instead of depending on another folder.
- Do not inflate or compress the shot count merely to fill a template.

## Image Rules

- One storyboard group equals exactly one composite storyboard image. Combine every panel in that group into a single vertical `9:16` storyboard sheet in chronological reading order.
- Never export one image per panel or one separate 9:16 image for each shot. For example, four shots must produce one 9:16 sheet containing four labeled panels, not four independent images.
- Design the source video and the composite storyboard sheet for a vertical `9:16` frame. The sheet must be at least `1080×1920`; every panel must clearly communicate a shot composed for the eventual 9:16 video.
- Give every panel a clear border and exact panel ID matching the TXT. Keep the sequence readable from top to bottom and left to right. If the full group cannot stay readable on one sheet, reduce the group size and create a new group.
- Produce storyboard panels as high-definition full-color realistic painted frames. Do not use line art, monochrome sketches, grayscale boards, rough animatics, or unfinished concept rendering.
- Use clean cinematic color, controlled detail, smooth tonal transitions, readable large shapes, and stable lighting. Avoid heavy texture, film grain, tiny unreadable action, noisy brushwork, or decorative layouts.
- Keep every panel legible: clear silhouettes, readable staging, explicit motion, stable axis, and distinct shot scale.
- Create one separate character asset image for every identifiable character or stable action-bearing character archetype. Never combine multiple different characters on one character sheet.
- Every character image must contain exactly the same character in four required views: front full body, side full body, back full body, and an enlarged straight-on frontal face close-up. The close-up must face the camera directly, not use a three-quarter or profile angle.
- When copying a reference video, the character’s clothing silhouette, role cues, and general styling may reference the source wardrobe, but the face must be visibly redesigned and must not reproduce or closely match the source actor’s identity.
- Action-bearing crowds, guards, residents, monsters, or enemy units must receive separate one-character sheets for each stable archetype used. Only distant, anonymous, non-acting silhouettes may remain solely inside a scene sheet.
- Perform a reverse character audit before delivery: inspect every storyboard panel, identify every visible person, creature, or unit that acts or must remain identifiable, and verify that it has a matching independent character sheet. Do not rely only on the script cast list. Record the mapping in `人物资产核对`.
- Combine all props used by the group into one 16:9 sheet. A featured product is not an ordinary prop and must not be represented only on this prop sheet.
- When the user supplies multiple reference images of the featured product, assemble all supplied views and required derived states into exactly one separate 16:9 product asset sheet. Preserve the product's exact shape, material, color, construction, branding, packaging, and visible details; do not invent unsupported views or states. Give this file a name containing `product`, and copy the same combined sheet into every storyboard group in which the product appears.
- Create exactly one 16:9 scene sheet for every distinct scene used by the group. Combine multiple useful angles of the same scene into that sheet; do not substitute one generic scene image for several different spaces. Leave incidental, non-acting NPCs embedded in the scene asset when appropriate.
- Render reusable color assets with clean cinematic high-end 3D forms, restrained texture, smooth tonal transitions, and readable large shapes.
- Do not trust image generation for exact text. Keep interfaces blank or abstract and place exact HUD, dialogue, signage, and panel IDs afterward.

## Asset Audit

Classify every needed visual as one of:

- `reuse`: supplied and sufficient;
- `derive`: can be composed or cropped from supplied material without identity drift;
- `generate`: missing and continuity-critical;
- `in-frame only`: temporary smoke, sparks, fragments, leaks, transient damage, or one-off effects that do not merit a standalone asset.

Report the audit before generating missing assets when the user has not already approved the exact set. Never regenerate a usable character merely to make the asset pack stylistically uniform.

## Product-Asset Gate

Treat a prominently featured, demonstrated, sold, replaced, branded, or plot-relevant commercial item as a product, not an ordinary prop.

- At the first inspection pass, check whether the script or reference video contains a product.
- If a product appears, verify that the user has supplied usable product asset images in the current project. Do not infer the product’s exact shape, color, branding, packaging, front/back construction, or held state from low-detail video frames.
- If product assets are missing, immediately stop the current turn. Ask the user to provide the product asset images, preferably front, back, side or three-quarter views, packaging, and any required held or flat-lay state. Do not continue shot design, character generation, scene generation, storyboards, or packaging in that turn.
- If the supplied images do not show a product feature required by the reference action, stop again and request the missing view instead of inventing it.
- Resume only after the required product images are available. Reuse their exact product identity throughout all storyboards and product shots.

## Reference-Video Fidelity

When the task is to copy or reproduce a reference video, treat the source as authoritative for plot events, dialogue, scene content, action order, performance meaning, and speaking delivery.

- Transcribe dialogue in the exact language spoken in the source. Chinese speech stays Chinese, English speech stays English, and other languages stay in their original language.
- Preserve the original wording as closely as the audio permits, including forms of address, particles, repetition, interruptions, pauses, slang, and emotional emphasis. Do not translate, polish, summarize, localize, or rewrite it.
- Use one `对白` field only. Do not add a translated duplicate unless the user explicitly asks for bilingual dialogue.
- Preserve visible source-language signage, captions, and interface text when they are part of the copied content and are legible.
- Change only the elements the user explicitly requested to replace, such as character names, faces, a featured product, or specified branding. When a replacement name occurs inside dialogue, replace only that name and preserve the rest of the sentence and its original language.
- If a word cannot be heard reliably, write `[听辨不清]` or ask the user instead of inventing or translating it.

## TXT Is Authoritative

Include a TXT file in every group. For every panel record: panel ID, time range, shot size, camera angle, camera movement, action and visual composition, character positions, performance/emotion, source-language dialogue, sound, continuity notes, and video-model constraints. When working from a reference video, the `表演/情绪` field must state any exaggerated expression, what it communicates, and how the line is delivered. Add a `人物资产核对` section naming every named character, action-bearing NPC/crowd archetype, creature group, and enemy unit visible in the group. If the storyboard image conflicts with the TXT, correct the image or clearly treat the TXT as the source of truth.

Write the TXT structure and field labels in Chinese by default. Use Chinese labels such as `分组`、`覆盖段落`、`格数`、`故事板文件数`、`连续性锁定`、`分镜`、`时间码`、`景别`、`机位/角度`、`运镜`、`画面/事件`、`人物站位`、`表演/情绪`、`对白`、`声音`、`连续性`、`视频模型约束` and `人物资产核对`. `故事板文件数` must always be `1`, because every group uses one composite storyboard sheet. The `对白` value must retain the reference video’s original spoken language and wording. Do not translate it or add separate `中文对白`/`英文对白` fields unless the user explicitly requests bilingual dialogue. Do not output English production headings such as `TIME`, `SHOT SIZE`, `CAMERA ANGLE`, or `IMAGE / ACTION` unless the user explicitly requests an English production sheet.

If the user says to ignore the timeline or does not provide reliable timing, keep the Chinese field `时间码` but write `待剪辑` or `未指定`; never invent exact timestamps. If timing is supplied or derived from an approved edit, retain it precisely.

## Delivery Contract

- Give every storyboard group its own folder. Include exactly one 9:16 color composite storyboard sheet containing all panels in that group, one separate four-view sheet per character, one prop sheet, one sheet per distinct scene, one separate combined 16:9 product asset sheet when a product appears, and one authoritative TXT shot specification. The product sheet must be a real image file separate from the prop sheet and storyboard, combining the user-supplied product references into one image. A group folder is incomplete if any required asset category is missing without an explicit `无` statement in the TXT.
- Duplicate shared references into each group that needs them so every folder works independently.
- When delivering multiple storyboard groups, place all complete group folders under one parent delivery directory and provide one validated ZIP containing them all.
- Keep internal folder and filenames short and extraction-safe. Prefer ASCII ordering prefixes and avoid control characters, trailing spaces, path traversal, or temporary suffixes.
- Never package `.writing`, `.tmp`, partial downloads, hidden editor files, or unfinished outputs.
- Build ZIP files atomically, test every member with CRC, and run the package validator against both the delivery directory and the final ZIP before presenting a download.
- For user-facing delivery, save the verified artifact persistently and use a fresh filename when replacing a failed or stale attachment.

## Validation

Run:

```bash
python3 scripts/validate_storyboard_package.py /absolute/path/to/delivery \
  --zip /absolute/path/to/delivery.zip
```

Fix every reported error before delivery. Also visually inspect every storyboard sheet and every character sheet; automated checks cannot verify identities, staging, panel clarity, the required front/side/back/straight-on close-up views, facial redesign, scene-count accuracy, or accidental cross-contamination. Confirm that every TXT panel appears inside the group’s one composite storyboard image and that no panel was exported as a separate storyboard file. Manually confirm that the number of scene sheets equals the number of distinct scenes in the group.

For every group whose TXT `产品资产` value is not `无`, confirm that the folder contains exactly one readable 16:9 image whose filename includes `product`. Open it and verify that it is a standalone combined product asset sheet containing the supplied product views, rather than a prop sheet, storyboard crop, placeholder, or text-only reference. If the TXT says `产品资产：无`, confirm that the source group truly contains no featured product.

## User Corrections

Treat the user’s latest correction as a durable production rule when it is phrased as a standard. Apply it to subsequent groups and update this skill when the user explicitly asks to change the standard. Keep episode-specific plot facts outside the skill unless the user identifies them as permanent series canon.
