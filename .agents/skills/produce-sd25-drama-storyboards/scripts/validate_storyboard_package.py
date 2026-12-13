#!/usr/bin/env python3
"""Validate the SD2.5 directory and final ZIP. Visual or audio acceptance is separate."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile

from PIL import Image

from plan_english_dialogue import (
    MAX_ENGLISH_WORDS, PAGE_SLOTS, TIERS, WORD, english_word_count, panel_count, plan_dialogue,
)

MAX_IMAGES = 30
MAX_IMAGE_BYTES = 8_000_000
MAX_PROMPT_CHARACTERS = 10_000
NO_STORYBOARD_NUMBERS = "禁止将故事板的镜号、格内编号带入视频画面。"
EFFECT_REFERENCE_ONLY = "本图仅提供特效样式参考，不带入到视频的任何一帧中。"
SECTIONS = ("上传图片", "成片公共规则", "全段执行", "逐镜提示词")
FIELDS = (
    "景别与机位", "运镜", "可见人物", "入镜状态", "动作与表演", "画面执行",
    "出镜状态", "对白", "声音", "彩色参考",
)
SEVEN_FIELDS = ("景别与机位", "运镜", "可见人物", "画面与动作", "对白", "声音", "彩色参考")
PLATE_SLOT = re.compile(
    r"(左上|右上|左下|右下)(?:格)?[ \t]*(?:(?:是|为|对应)[ \t]*)?"
    r"(?:(?:分镜|镜号|第)[ \t]*)?(\d{2})(?!\d)"
)
NORMAL_SCENE_VIEW = re.compile(r"正常视角|常规视角|平视|正打")
SECTION = re.compile(r"^【([^】]+)】[ \t]*$", re.M)
CONTINUOUS = re.compile(r"^连续镜头：[ \t]*(\d{2})[–-](\d{2})[ \t]*[｜|][ \t]*(\S[^\n]*)$", re.M)
CUT_PLAN = re.compile(r"^切点计划：[ \t]*(\S[^\n]*)$", re.M)
HARD_CUT = re.compile(r"硬切[ \t]*(\d{2})(?!\d)")
GROUPWIDE_CAMERA = re.compile(r"(?:全段|全组|全程)[ \t]*(?:一镜到底|无切|不切)")
SHOT_CUT = re.compile(r"(\d{2})→(\d{2})")
SCENE_VIEWS = ("正打", "反打", "鸟瞰")
SCENE_REF = re.compile(r"^共用场景参考「([^」|]+)」(正打|反打|鸟瞰|状态)(?:、(正打|反打|鸟瞰))?。")
REF = re.compile(r"^@图(\d+)（([^）\n]+)）\s*(\S.*)$", re.M)
TITLE = re.compile(r"^分镜编号：[ \t]*(\d{2})[ \t]*[｜|][ \t]*@图(\d+)[ \t]+镜号[ \t]*(\d{2})[ \t]*$", re.M)
LEGACY_TITLE = re.compile(r"^分镜编号：\s*(\d{2})\s*[｜|]\s*@图(\d+)\s*第\s*(\d)\s*格\s*（([^）\n]+)）[^\n]*$", re.M)
PAGE = re.compile(r"\d+_(分镜头故事板|彩色净板|净板)_(\d{2})(?:-(\d{2}))?\.png")
MAP = re.compile(
    r"^-[ \t]+(\d{2})[ \t]*\|[ \t]*([^\s|]+)[ \t]*\|[ \t]*@图(\d+)[ \t]+([^\s|]+)"
    r"(?:[ \t]*\|[ \t]*@图(\d+)[ \t]+([^\s|]+))?[ \t]*$"
)
HANS = re.compile(r"[\u3400-\u9fff]")
TEMP_SUFFIXES = {".tmp", ".part", ".writing", ".download"}


def safe_path(name: str) -> bool:
    path = PurePosixPath(name)
    return bool(name and path.parts and not path.is_absolute() and not re.match(r"^[A-Za-z]:", name)
                and "\\" not in name and not any(part in ("..", ".") or part.startswith(".") for part in name.split("/") if part)
                and path.suffix.lower() not in TEMP_SUFFIXES)


def verify_image(path: Path, exact_ratio: bool) -> None:
    if path.stat().st_size > MAX_IMAGE_BYTES:
        raise ValueError(f"{path.name}: single image exceeds 8 MB ({path.stat().st_size} bytes)")
    with Image.open(path) as img:
        if img.format != "PNG":
            raise ValueError(f"{path.name}: reference must be a PNG")
        img.verify()
    with Image.open(path) as img:
        img.load()
        width, height = img.size
        # Approved standalone assets allow a one-pixel rounding difference.
        if abs(width * 9 - height * 16) > (0 if exact_ratio else 16):
            raise ValueError(f"{path.name}: expected a 16:9 canvas, got {width}x{height}")


def split_sections(text: str, *, legacy_prompt: bool = False) -> dict[str, str]:
    headings = list(SECTION.finditer(text))
    if len(headings) != len(SECTIONS) or [m[1] for m in headings] != list(SECTIONS):
        raise ValueError("Prompt sections must follow the six-part SD2.5 template")
    intro = text[:headings[0].start()]
    overview = r"(?:本段剧情：[ \t]*\S[^\n]*\n\s*)?" if legacy_prompt else ""
    ability = r"本段能力：[ \t]*\S[^\n]*\n\s*"
    match = re.match(rf"^分组：[^\n]+\n\s*(?P<ability>{ability})?{overview}播放顺序：[ \t]*\S", intro)
    if not match or (not legacy_prompt and re.search(r"^[ \t]*本段剧情[：:]", text, re.M)):
        raise ValueError("新版段首依次为分组、可选的本段能力、播放顺序。复查带剧情摘要的旧版用 --review-previous")
    ability_labels = re.findall(r"^[ \t]*本段能力[：:]", text, re.M)
    if len(ability_labels) != int(bool(match["ability"])):
        raise ValueError("本段能力只可在播放顺序前出现一次")
    values = {}
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        values[heading[1]] = text[heading.end():end].strip()
    return values


def page_map(refs: dict[int, str], approved_exception: bool, *, shared_scenes: bool = False):
    boards = {}
    plates = {}
    for number, name in refs.items():
        match = PAGE.fullmatch(name)
        if not match:
            continue
        first, last = int(match[2]), int(match[3] or match[2])
        target = boards if match[1] == "分镜头故事板" else plates
        if not 1 <= first <= last or last - first > 3 or (first, last) in target:
            raise ValueError(f"{name}: invalid or duplicate sheet range")
        if last == first and match[3]:
            raise ValueError(f"{name}: a single-shot sheet uses one number")
        target[first, last] = number
    if shared_scenes and plates:
        raise ValueError("Shared scene trials use standalone scene references")
    if not boards or (not shared_scenes and boards.keys() != plates.keys()):
        raise ValueError("Storyboard and clean plate sheet ranges must be identical in the default mode")
    positions = {}
    ranges = sorted(boards)
    for idx, (first, last) in enumerate(ranges):
        count = last - first + 1
        if first != len(positions) + 1 or (count < 4 and idx < len(ranges)-1 and not approved_exception):
            raise ValueError("Sheet ranges must be continuous and non-final partial sheets must be approved")
        for slot, shot in enumerate(range(first, last + 1)):
            positions[shot] = (boards[first, last], plates.get((first, last)), slot + 1, PAGE_SLOTS[slot])
    return positions


def validate_nineteen_exception(record: str, words: int, positions: dict) -> None:
    """19 is not a default tier; validate the approval record, not its authenticity."""
    entries = re.findall(r"^分组例外：[ \t]*(\S[^\n]*)$", record, re.M)
    if len(entries) != 1:
        raise ValueError("19 shots require exactly one explicit, approved 19-shot exception")
    fields = [part.strip() for part in entries[0].split("|")]
    baseline = panel_count(words)
    if (len(fields) != 4 or fields[0] != "19镜" or baseline not in (18, 20)
            or fields[1] != f"原档{baseline}镜"
            or any(not part or part in {"无", "待定", "待批准", "未批准", "未确认", "N/A", "-"}
                   or re.search(r"待批准|未批准|待确认|未确认|未回复", part)
                   for part in fields[2:])):
        raise ValueError("19 shots require approved source-shot reason and approval evidence for the actual 18- or 20-shot tier")
    for index, shot in enumerate(range(1, 20)):
        current = positions[shot][0]
        if ((index % 4) == 0 and index and positions[shot - 1][0] == current
                or (index % 4) != 0 and positions[shot - 1][0] != current):
            raise ValueError("An approved 19-shot group must use 4+4+4+4+3 paired sheets")


def check_reference_roles(
    refs: dict[int, str], descriptions: dict[int, str], positions: dict[int, tuple[int, int | None, int, str]],
    *, shared_scenes: bool = False,
) -> set[int]:
    boards = set()
    plate_slots = {}
    for shot, (board, plate, _, slot_name) in positions.items():
        boards.add(board)
        if plate is not None:
            plate_slots.setdefault(plate, []).append((slot_name, f"{shot:02d}"))
    for plate, expected in plate_slots.items():
        description = descriptions[plate]
        if "场景资产" not in description or PLATE_SLOT.findall(description) != expected:
            raise ValueError(f"@图{plate}: mark the clean plate as 场景资产 and declare each matching shot slot")

    standalone = set(refs) - boards - set(plate_slots)
    shared = {number for number in standalone if descriptions[number].startswith("共用场景参考")}
    scene_candidates = shared if shared_scenes else {
        number for number in standalone if "场景资产" in descriptions[number]
    }
    if not any(NORMAL_SCENE_VIEW.search(descriptions[number]) for number in scene_candidates):
        raise ValueError("Upload list must identify at least one standalone normal-view scene asset")

    for number, description in descriptions.items():
        if "特效概念图" in refs[number] or "特效概念图" in description:
            if not description.endswith(EFFECT_REFERENCE_ONLY):
                raise ValueError(f"@图{number}: each VFX concept entry must end with the reference-only statement")
    return shared if shared_scenes else set()


def check_shared_view_map(record: str, shared: set[int], descriptions: dict[int, str]) -> None:
    section = re.search(r"^【共用场景图位】[ \t]*\n(.*?)(?=^【|\Z)", record, re.S | re.M)
    if not section:
        raise ValueError("Shared scene trials need a location-by-location 【共用场景图位】")
    view_columns = r"[ \t]*\|[ \t]*".join(rf"{view} @图(\d+)" for view in SCENE_VIEWS)
    row_format = re.compile(rf"- [ \t]*([^|]+?)\s*\|[ \t]*{view_columns}")
    locations = {}
    for line in section[1].splitlines():
        if not line.strip():
            continue
        row = row_format.fullmatch(line.strip())
        if not row or not row[1].strip() or row[1].strip() in locations:
            raise ValueError("Each scene map row must register one unique location with 正打, 反打 and 鸟瞰")
        locations[row[1].strip()] = dict(zip(SCENE_VIEWS, map(int, row.groups()[1:])))
    if not locations:
        raise ValueError("Shared scene trials must register their actual locations")
    views_by_ref = {}
    for number in shared:
        label = SCENE_REF.match(descriptions[number])
        if not label or label[1] not in locations or label[2] == label[3] or (label[2] == "状态" and label[3]):
            raise ValueError(f"@图{number} must declare its registered scene and actual view or stage")
        views_by_ref[number] = (label[1], set(filter(None, label.groups()[1:])))
    for location, view_map in locations.items():
        for view, number in view_map.items():
            source_location, source_views = views_by_ref.get(number, ("", set()))
            if location != source_location or view not in source_views:
                raise ValueError(f"{location} has no matching {view} image at @图{number}")
    if not any(views == {"正打"} for _, views in views_by_ref.values()):
        raise ValueError("Shared scene trials need at least one independent normal-view image")


RANGE_TITLE = re.compile(r"分镜编号：\s*(\d{2})[–-](\d{2})\s*｜(.+)｜同一镜连续拍")
MAPPED_FIELDS = ("可见人物", "动作与表演", "对白", "彩色参考")
REF_NUMBER = re.compile(r"@图(\d+)")
FIELD_LABEL = re.compile(r"(?:" + "|".join((*FIELDS, "画面与动作")) + r")\s*[：:]")


def page_title(first, last, positions):
    pieces = []
    while first <= last:
        board = positions[first][0]
        stop = first
        while stop < last and positions[stop + 1][0] == board:
            stop += 1
        suffix = f"–{stop:02}" if stop != first else ""
        pieces.append(f"@图{board} 镜号{first:02}{suffix}")
        first = stop + 1
    return " → ".join(pieces)


def expand_camera_blocks(text, positions, ordinary_fields):
    """One block per camera take. Expand beat columns without duplicating a cut."""
    shots, segments = {}, []
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    i = 0
    while i < len(lines):
        title = lines[i]
        i += 1
        span = RANGE_TITLE.fullmatch(title)
        single = TITLE.fullmatch(title)
        if span:
            first, last = int(span[1]), int(span[2])
            if not 1 <= first < last <= len(positions):
                raise ValueError(f"非法连续范围 {title}")
            if span[3].strip().replace("-", "–") != page_title(first, last, positions):
                raise ValueError(f"连续范围页号或格号不符 {title}")
            segments.append((first, last))
        elif single:
            first = last = int(single[1])
            if first not in positions or (int(single[2]), int(single[3])) != (positions[first][0], first):
                raise ValueError(f"独立镜页号或格号不符 {title}")
        else:
            raise ValueError(f"应为独立镜或连续段标题，检查额外栏位和旧标题 {title}")
        if first != len(shots) + 1:
            raise ValueError(f"有效格遗漏、重复或乱序 {title}")
        numbers = range(first, last + 1)
        for n in numbers:
            shots[n] = ((positions[n][0], n), {})
        for field in FIELDS if span else ordinary_fields:
            if i == len(lines):
                raise ValueError(f"{title} 缺少{field}")
            key, _, value = lines[i].partition("：")
            i += 1
            value = value.strip()
            if key != field or not value or FIELD_LABEL.search(value):
                raise ValueError(f"{title} 栏位缺失、重复或错序，应为{field}")
            if span and field in MAPPED_FIELDS:
                entries = value.split("｜")
                if len(entries) != len(numbers):
                    raise ValueError(f"{title} {field}拍数不符")
                for n, entry in zip(numbers, entries, strict=True):
                    label, _, item = entry.strip().partition("：")
                    if label != f"{n:02}" or not item.strip() or re.search(r"(?:^|[|；])\s*\d{2}：", item):
                        raise ValueError(f"{title} {field}应依次映射到{n:02}")
                    shots[n][1][field] = item.strip()
            else:
                if span and re.search(r"(?:^|｜)\s*\d{2}：", value):
                    raise ValueError(f"{title} {field}须整条共用")
                for n in numbers:
                    shots[n][1][field] = value if field != "出镜状态" or n == last else ""
    if list(shots) != list(positions):
        raise ValueError("摄影镜头未覆盖所有有效格")
    return shots, segments


def check_current_layout(prompt, record, model, production, segments, positions, refs, shared):
    count = len(model)
    cameras = count - sum(b - a for a, b in segments)
    summary = f"｜SD2.5 一次提交｜{count}格｜{cameras}个摄影镜头｜{cameras-1}处切点"
    headers = re.findall(r"^分组：(.+)$", prompt, re.M)
    if len(headers) != 1 or not headers[0].rstrip().endswith(summary):
        raise ValueError(f"分组行应以 {summary} 结尾")
    if not re.search(r"^播放顺序：.*普通独立镜头一个都不能少，连续段每格拍点必须呈现", prompt, re.M):
        raise ValueError("播放顺序缺少独立镜和连续拍点覆盖要求")
    if re.search(r"参考\s*优先级|优先级为|参考顺序为", prompt):
        raise ValueError("删除参考排序指令")
    public = prompt.partition("【成片公共规则】")[2].partition("【全段执行】")[0]
    required = ("景别", "机位", "角度", "构图", "身份", "人数", "占比", "空间层次", "站位", "朝向",
                "视线", "动作", "姿态", "移动", "受力", "接触", "特效范围", "禁止给线稿直接上色", "正式彩色资产控制成片外观")
    if any(term not in public for term in required):
        raise ValueError("请核对彩色成片公共规则")
    if record.count("【逐镜图位】") != 1:
        raise ValueError("逐镜图位必须唯一")
    plates = {v[1] for v in positions.values()} - {None}
    boards = {v[0] for v in positions.values()}
    for n in model:
        fields, other = model[n][1], production[n][1]
        for key, value in fields.items():
            numbers = REF_NUMBER.findall(value)
            if numbers != REF_NUMBER.findall(other[key]):
                raise ValueError(f"{n:02} 两份 TXT 的{key}引用不符")
            used = set(map(int, numbers))
            if used - refs.keys() or used & (shared | boards):
                raise ValueError(f"{n:02} {key}图号越界、重复引用故事板或共用场景")
            if used & plates:
                plate = positions[n][1]
                if key != "彩色参考" or used & plates != {plate} or numbers.count(str(plate)) != 1:
                    raise ValueError(f"{n:02} 净板图号与格位不符")
        if fields["彩色参考"] != other["彩色参考"]:
            raise ValueError(f"{n:02} 彩色参考与实际阶段不符")


def check_cut_plan(prompt: str, record: str, model, production, segments, *, current=False) -> None:
    intro = prompt.partition("【上传图片】")[0]
    model_plan = CUT_PLAN.findall(intro)
    if (len(model_plan) != 1 or CUT_PLAN.findall(prompt) != model_plan
            or not re.search(r"^播放顺序：[^\n]+\n切点计划：[^\n]+\s*$", intro, re.M)):
        raise ValueError("The prompt must have one 切点计划 directly below 播放顺序")
    if CUT_PLAN.findall(record) != model_plan:
        raise ValueError("Prompt and production record must have the same locked cut plan")
    if GROUPWIDE_CAMERA.search(prompt) or "途中无切" in CONTINUOUS.sub("", prompt):
        raise ValueError("Scope the continuous-camera direction to its numbered segment")

    transitions = [] if model_plan[0] == "无" else model_plan[0].split("、")
    pairs = [SHOT_CUT.fullmatch(item.strip()) for item in transitions]
    if any(pair is None for pair in pairs):
        raise ValueError("Use ordered adjacent pairs such as 06→07、07→08, or 无")
    continuous_after = {shot for start, end in segments for shot in range(start, end)}
    expected = [(shot, shot + 1) for shot in range(1, len(model)) if shot not in continuous_after]
    declared = [tuple(map(int, pair.groups())) for pair in pairs]
    if declared != expected:
        raise ValueError("Cut plan and continuous headings must account for every adjacent pair without overlap")
    cut_after = dict(expected)
    for shots in (model, production):
        for number, (_, fields) in shots.items():
            field = "画面与动作" if "画面与动作" in fields else "出镜状态"
            if current:
                for key, value in fields.items():
                    if "硬切" in value and (key != field or value.count("硬切") != 1
                                           or not re.search(r"硬切\d{2}[。.]?$", value)):
                        raise ValueError(f"{number:02} 硬切只能标在实际摄影镜头末尾")
            target = [f"{cut_after[number]:02}"] if number in cut_after else []
            if (HARD_CUT.findall(fields[field]) != target
                    or any(HARD_CUT.search(value) for name, value in fields.items() if name != field)):
                raise ValueError(f"Shot {number:02}: the numbered cut must match the plan in {field}")


def parse_shots(text: str, field_order: tuple[str, ...], *, prompt: bool, legacy_titles: bool = False):
    title_pattern = LEGACY_TITLE if legacy_titles else TITLE
    continuous = list(CONTINUOUS.finditer(text))
    if len(continuous) != len(re.findall(r"^连续镜头：", text, re.M)):
        raise ValueError("Continuous camera headings must declare a range and a camera path")
    last_end = 0
    available = {int(title[1]) for title in title_pattern.finditer(text)}
    for segment in continuous:
        start, end = int(segment[1]), int(segment[2])
        next_title = title_pattern.search(text, segment.end())
        if (start <= last_end or start >= end or not set(range(start, end + 1)) <= available
                or next_title is None or int(next_title[1]) != start or text[segment.end():next_title.start()].strip()):
            raise ValueError(f"Continuous camera range {start:02}–{end:02} must start at its first shot and cover consecutive shots")
        last_end = end
    text = CONTINUOUS.sub("", text) if continuous else text
    titles = list(title_pattern.finditer(text))
    if not titles or len(titles) != len(re.findall(r"^分镜编号：", text, re.M)):
        raise ValueError("Shot headers must use the expected board image and shot number format")
    shots = {}
    for index, title in enumerate(titles):
        number = int(title[1])
        if number != index + 1:
            raise ValueError(f"Unexpected or repeated shot number {number:02}")
        end = titles[index + 1].start() if index < len(titles)-1 else len(text)
        raw_lines = [line.strip() for line in text[title.end():end].splitlines() if line.strip()]
        if len(raw_lines) < len(field_order) or (prompt and len(raw_lines) != len(field_order)):
            raise ValueError(f"Shot {number:02}: expected {len(field_order)} fields")
        values = {}
        for expected, line in zip(field_order, raw_lines):
            key, sep, value = line.partition("：")
            if not sep or key != expected or not value.strip():
                raise ValueError(f"Shot {number:02}: missing or misplaced field {expected}")
            values[key] = value.strip()
        header = (int(title[2]), int(title[3]))
        if legacy_titles:
            header += (title[4],)
        shots[number] = (header, values)
    return shots


def spoken_words(dialogue: str) -> int:
    if dialogue == "无":
        return 0
    phrases = re.findall(r'“([^”]+)”|"([^"]+)"', dialogue)
    words = [left or right for left, right in phrases]
    if not words or any(HANS.search(word) for word in words):
        raise ValueError("Spoken text must be quoted approved English")
    return sum(english_word_count(word) for word in words)


def check_manifest(root: Path, files: dict[str, Path]) -> None:
    lines = (root / "SHA256.txt").read_text(encoding="utf-8-sig").splitlines()
    manifested = {}
    for line in lines:
        match = re.fullmatch(r"([0-9a-f]{64})  (\S.*)", line)
        if not match or not safe_path(match[2]) or match[2] in manifested:
            raise ValueError("Invalid or repeated SHA256 manifest entry")
        manifested[match[2]] = match[1]
    if set(manifested) != files.keys() - {"SHA256.txt"}:
        raise ValueError("SHA256 manifest must cover every deliverable file except itself")
    for name, digest in manifested.items():
        if hashlib.sha256(files[name].read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA256 mismatch: {name}")


def check_source_review(record: str, map_rows: list, *, allow_missing: bool = False) -> None:
    """Check coverage and explicit decisions only. Fidelity requires reading the source and images."""
    sections = re.findall(r"^【原分镜复核】[ \t]*\n(.*?)(?=^【|\Z)", record, re.S | re.M)
    if allow_missing and "【原分镜复核】" not in record:
        return
    if len(sections) != 1:
        raise ValueError("制作记录须有且仅有一段【原分镜复核】")
    lines = [line.strip() for line in sections[0].splitlines() if line.strip()]

    def has_detail(value: str) -> bool:
        return bool(value.strip()) and value.strip() not in {"待核", "待定", "未核", "不符", "无", "通过", "同上", "略", "-"}

    if not lines or not lines[0].startswith("原分镜版本：") or not has_detail(lines[0].removeprefix("原分镜版本：")):
        raise ValueError("请标明实际查阅的原分镜版本及适用修订")
    if len(lines) - 1 != len(map_rows):
        raise ValueError("原分镜复核须逐行覆盖所有有效镜头")
    for line, mapped in zip(lines[1:], map_rows, strict=True):
        fields = [field.strip() for field in line.split("|")]
        if len(fields) != 6 or fields[:2] != [f"- {mapped[1]}", mapped[2]]:
            raise ValueError(f"原分镜复核格式或映射不符，预期播放号 {mapped[1]}、源 ID {mapped[2]}")
        _, source_id, requirement, prompt, board, agreement = fields
        if (not has_detail(requirement) or agreement != "图文通过"
                or not prompt.startswith("词通过 ") or not has_detail(prompt.removeprefix("词通过 "))
                or not board.startswith("图通过 ") or not has_detail(board.removeprefix("图通过 "))):
            raise ValueError(f"{source_id} 原镜要点、词图核对依据或三轮通过结论不完整")


def check_tier(record: str, tier: str, words: int, count: int, *, old: bool) -> None:
    modes = re.findall(r"^分组模式：[ \t]*([^\n]*)$", record, re.M)
    if tier not in TIERS:
        raise ValueError(f"Unknown grouping tier: {tier}")
    if (modes or not old) and [m.strip() for m in modes] != [TIERS[tier]]:
        raise ValueError(f"制作记录须与预排一致，单列一次 分组模式：{TIERS[tier]}")
    expected = panel_count(words, tier)
    if count != expected:
        if tier == "reduced":
            raise ValueError(f"{words}词减档共{expected}格，含对白期间的反应格，不能另加或用分组例外补回")
        if not re.search(r"^分组例外：[ \t]*\S", record, re.M):
            raise ValueError(f"{words}词标准档应为{expected}格。核对实际模式及批准例外")


def check_playback(prompt: str, count: int) -> None:
    order = re.findall(r"^播放顺序：([^\n]+)$", prompt, re.M)
    if (len(order) != 1 or re.findall(r"全部(\d+)格", order[0]) != [str(count)]
            or "不得漏格、跳格、合并、调序、重复或提前结束" not in order[0]):
        raise ValueError(f"播放顺序须按模板明确演完全部{count}格并保留完整执行要求")


def check_speech_limits(record, speeches, segments):
    """Count full turns for coverage and only audible words for each camera take."""
    def notes(label, size):
        result = {}
        for row in re.findall(rf"^{label}：(.*)$", record, re.M):
            parts = [p.strip() for p in row.split("|")]
            if (len(parts) != size or parts[0] in result
                    or any(v in {"", "无", "待核", "-", "待定", "略"} for v in parts)):
                raise ValueError(f"{label}依据重复或不完整")
            result[parts[0]] = parts[1:]
        return result

    breaks = notes("另起发言", 2)
    outside = notes("组外续词", 2)
    evidence = notes("长对白", 3)
    turns = []
    totals = {}
    camera = {n: a for a, b in segments for n in range(a, b + 1)}
    previous = 0
    for source, speaker, text, parts in speeches:
        if not parts or parts[0][0] < previous:
            raise ValueError(f"{source} 发言未按原声顺序登记")
        previous = parts[-1][0]
        if not turns or speaker != turns[-1][1] or source in breaks:
            breaks.pop(source, None)
            extra, = outside.pop(source, ["0"])
            if not re.fullmatch(r"\d+", extra):
                raise ValueError(f"{source} 组外续词须写非负词数")
            turns.append([source, speaker, int(extra)])
        turns[-1][2] += english_word_count(text)
        for n, part in parts:
            counts = totals.setdefault(camera.get(n, n), {})
            counts[speaker] = counts.get(speaker, 0) + english_word_count(part)
    for start, counts in totals.items():
        if len(counts) == 2 and sum(counts.values()) > 15:
            raise ValueError(f"{start:02} 起同一摄影镜头双人对白超过15词，须拆开安排")
    for source, speaker, count in turns:
        if count >= 12:
            mode, reason = evidence.pop(source, ("", ""))
            if mode not in {"变化", "持续"} or not reason:
                raise ValueError(f"{source} {speaker}连续发言{count}词，须记长对白画面变化或持续表演依据")
    if breaks or outside or evidence:
        raise ValueError("发言依据未对应实际发言首句或词数")


def check_dialogue_map(record: str, model: dict, words: int, tier: str, *, segments=None) -> None:
    """Match approved spans to the audible words on each shot, including listener coverage."""
    blocks = re.findall(r"^【对白映射】[ \t]*\n(.*?)(?=^【|\Z)", record, re.M | re.S)
    if not words and any(fields["对白"] != "无" for _, fields in model.values()):
        raise ValueError("无词音效写在声音栏，无对白格统一写无")
    if not words and not blocks:
        return
    if len(blocks) != 1 or not blocks[0].strip():
        raise ValueError("有对白时在制作记录填写一份【对白映射】")
    if not words and blocks[0].strip() == "无":
        return

    expected = {n: [] for n in model}
    units, sources = [], set()
    speeches = []
    labels = {"同期": "", "画外": "画外音，", "旁白": "旁白，", "心声": "心声，",
              "无线电": "无线电，", "隔门": "隔门声，", "广播": "广播，", "设备": "设备音，"}
    for line in blocks[0].splitlines():
        if not line.strip():
            continue
        cols = [c.strip() for c in line.strip().removeprefix("- ").split("|")]
        if len(cols) != 5 or not all(cols):
            raise ValueError("对白映射每行填写源句ID、说话人、完整原文、本组范围、逐格片段")
        source, speaker, text, scope, spans = cols
        if source in sources:
            raise ValueError(f"{source} 同一源句须合列一次")
        sources.add(source)
        if scope == "全句":
            first, last = 0, len(text)
        elif re.fullmatch(r"\d+:\d+", scope):
            first, last = map(int, scope.split(":"))
        else:
            raise ValueError(f"{source} 本组范围须为全句或原文区间")
        cursor = first
        previous_shot = 0
        parts = []
        for spec in spans.split("、"):
            item = re.fullmatch(r"(\d{2})/([^/]+?)(反应)?/(\d+):(\d+)(?:/([^/]+))?", spec.strip())
            if not item or item[2] not in labels or bool(item[3]) != bool(item[6]):
                raise ValueError(f"{source} 片段格式错误，听者反应须标明触发词")
            n, start, end = int(item[1]), int(item[4]), int(item[5])
            if (n not in model or n <= previous_shot or not 0 <= cursor <= start < end <= last <= len(text)
                    or text[cursor:start].strip()):
                raise ValueError(f"{source} 格号或原文区间有误，检查跨镜漏词、重读、倒序")
            part = text[start:end].strip()
            if item[3] and item[6] not in WORD.findall(part):
                raise ValueError(f"{source} 第{n:02}格的反应词必须出现在该格实际发声片段")
            parts.append((n, part))
            expected[n].append((labels[item[2]] + speaker, part))
            units.append(dict(id=source, speaker=speaker, text=text, start=start, end=end))
            previous_shot, cursor = n, end
        speeches.append((source, speaker, text, parts))
        if text[cursor:last].strip():
            raise ValueError(f"{source} 未完整覆盖本组尾词")
    if segments is not None:
        check_speech_limits(record, speeches, segments)
    groups = plan_dialogue(units, tier)
    if len(groups) != 1 or groups[0]["words"] != words:
        raise ValueError("对白映射与实际发声词数不符")
    for n, rows in expected.items():
        dialogue = model[n][1]["对白"]
        if not rows and dialogue == "无":
            continue
        # Parse quotations in order, without treating punctuation inside a line as a separator.
        for label, part in rows:
            match = re.match(re.escape(label) + r"(?:继续)?说：“" + re.escape(part) + r"”", dialogue)
            if not match:
                raise ValueError(f"第{n:02}格请核对发声人、画外标注与实际原词，反应格也需保留原声")
            dialogue = dialogue[match.end():].lstrip()
        if dialogue:
            raise ValueError(f"第{n:02}格出现无对应原文的对白或标记")


def validate(root: Path, *, legacy_prompt: bool = False, seven_fields: bool = False,
             review_old_record: bool = False, review_previous: bool = False,
             tier: str = "standard", review_1026: bool = False) -> int:
    if not root.is_dir():
        raise ValueError(f"Directory not found: {root}")
    files = {path.relative_to(root).as_posix(): path for path in root.rglob("*") if path.is_file()}
    required = {"README.md", "制作记录.txt", "SD2.5_提示词.txt", "SHA256.txt"}
    if required - files.keys():
        raise ValueError(f"Missing package files: {sorted(required - files.keys())}")
    if any(not safe_path(name) or path.is_symlink() for name, path in files.items()):
        raise ValueError("Invalid path or symlink in delivery directory")
    if not files["README.md"].read_text(encoding="utf-8-sig").strip():
        raise ValueError("README.md is empty")
    raw_prompt = files["SD2.5_提示词.txt"].read_bytes().decode("utf-8-sig")
    prompt = raw_prompt.replace("\r\n", "\n")
    record = files["制作记录.txt"].read_text(encoding="utf-8-sig")
    if len(raw_prompt) > MAX_PROMPT_CHARACTERS:
        raise ValueError(f"Prompt exceeds {MAX_PROMPT_CHARACTERS:,} characters ({len(raw_prompt):,})")
    old = legacy_prompt or review_previous or review_old_record
    current = not (old or review_1026)
    parts = split_sections(prompt, legacy_prompt=old)
    rows = list(REF.finditer(parts["上传图片"]))
    refs = {int(match[1]): match[2] for match in rows}
    descriptions = {int(match[1]): match[3] for match in rows}
    if not 1 <= len(rows) <= MAX_IMAGES or [int(m[1]) for m in rows] != list(range(1,len(rows)+1)):
        raise ValueError("Upload list must number 1–30 actual images continuously")
    if len(set(refs.values())) != len(refs):
        raise ValueError("Each image must appear once in the upload list")
    actual = {f"参考图/{name}" for name in refs.values()}
    if set(files) != actual | required or any(not f.endswith(".png") for f in actual):
        raise ValueError("Package contents must match listed references and required documents")
    for number, name in refs.items():
        if not re.match(rf"0*{number}_", name) or "/" in name:
            raise ValueError(f"@图{number}: filename must match upload number")
        verify_image(files[f"参考图/{name}"], PAGE.fullmatch(name) is not None)
    allowed = set(refs)
    if {int(n) for n in re.findall(r"@图(\d+)", prompt)} - allowed:
        raise ValueError("Prompt contains unresolved @图 references")

    exception = bool(re.search(r"^分组例外：\s*\S", record, re.M))
    shared_scenes = bool(re.search(r"^场景模式：[ \t]*共用场景试拍[ \t]*$", record, re.M))
    if shared_scenes and legacy_prompt:
        raise ValueError("Use the current template for shared scene trials")
    positions = page_map(refs, exception and legacy_prompt, shared_scenes=shared_scenes)
    if not legacy_prompt:
        shared = check_reference_roles(refs, descriptions, positions, shared_scenes=shared_scenes)
    if shared_scenes:
        check_shared_view_map(record, shared, descriptions)
        outside_uploads = prompt.partition("【上传图片】")[0] + "\n" + "\n".join(
            parts[name] for name in SECTIONS if name != "上传图片"
        )
        if shared & {int(n) for n in re.findall(r"@图(\d+)", outside_uploads)}:
            raise ValueError("Shared scene image numbers belong in the upload list")
    board_numbers = {entry[0] for entry in positions.values()}
    public_numbers = {int(n) for n in re.findall(r"@图(\d+)", parts["成片公共规则"])}
    if not board_numbers <= public_numbers:
        raise ValueError("Public rules must bind all actual storyboard sheets")
    legacy_titles = legacy_prompt and not TITLE.search(parts["逐镜提示词"])
    if not legacy_titles and NO_STORYBOARD_NUMBERS not in parts["成片公共规则"]:
        raise ValueError("Public rules must prohibit storyboard shot numbers in the video")
    field_order = SEVEN_FIELDS if seven_fields else FIELDS
    model_text = parts["逐镜提示词"]
    if current:
        blocks = re.findall(r"^【逐镜提示词】[ \t]*\n(.*?)(?=^【|\Z)", record, re.M | re.S)
        if (len(blocks) != 1 or record.count("分镜编号：") != blocks[0].count("分镜编号：")
                or prompt.count("分镜编号：") != model_text.count("分镜编号：")
                or "连续镜头：" in record + prompt):
            raise ValueError("两份 TXT 各用一个【逐镜提示词】区，连续段只用范围标题")
        model, model_ranges = expand_camera_blocks(model_text, positions, field_order)
        production, record_ranges = expand_camera_blocks(blocks[0], positions, field_order)
    else:
        model_ranges = [tuple(map(int, match[:2])) for match in CONTINUOUS.findall(model_text)]
        record_ranges = [tuple(map(int, match[:2])) for match in CONTINUOUS.findall(record)]
        model = parse_shots(model_text, field_order, prompt=True, legacy_titles=legacy_titles)
        production = parse_shots(record, field_order, prompt=False, legacy_titles=legacy_titles)
    if model_ranges != record_ranges:
        raise ValueError("The two TXT files must declare the same continuous camera ranges")
    if current:
        check_current_layout(prompt, record, model, production, model_ranges, positions, refs, shared)
    if list(positions) != list(model) or list(model) != list(production):
        raise ValueError("Actual sheet coverage and the two TXT shot counts or orders disagree")

    if not legacy_prompt:
        check_cut_plan(prompt, record, model, production, model_ranges, current=current)

    mapping = re.search(r"^【逐镜图位】\s*\n(.*?)(?=^【|\Z)", record, re.S | re.M)
    if not mapping:
        raise ValueError("Production record must include 【逐镜图位】")
    map_rows = [MAP.fullmatch(line.strip()) for line in mapping[1].splitlines() if line.strip()]
    if any(row is None for row in map_rows) or [int(row[1]) for row in map_rows] != list(model):
        raise ValueError("Production record must map every valid shot to its exact storyboard and plate slots")
    if len({row[2] for row in map_rows}) != len(map_rows):
        raise ValueError("Stable shot IDs must distinguish each detailed shot")
    check_source_review(record, map_rows, allow_missing=legacy_prompt or review_old_record)
    words = 0
    for row, number in zip(map_rows, model, strict=True):
        board, plate, slot, slot_name = positions[number]
        header, fields = model[number]
        production_header, production_fields = production[number]
        locator = slot_name if legacy_titles else f"镜号{number:02}"
        mapped_plate = (int(row[5]), row[6]) if row[5] is not None else None
        expected_plate = (plate, locator) if plate is not None else None
        if (int(row[3]), row[4]) != (board, locator) or mapped_plate != expected_plate:
            raise ValueError(f"Shot {number:02}: production map doesn't match the actual scene mode and images")
        expected_header = (board, slot, slot_name) if legacy_titles else (board, number)
        if header != expected_header or production_header != header:
            raise ValueError(f"Shot {number:02}: the two TXT headers must match the actual board image and shot number")
        for field in ("可见人物", "对白"):
            if fields[field] != production_fields[field]:
                raise ValueError(f"Shot {number:02}: {field} differs between the two TXT files")
        if plate is not None and not re.search(rf"@图{plate}[ \t]*{locator}(?!\d)", fields["彩色参考"]):
            raise ValueError(f"Shot {number:02}: missing clean plate reference for the same shot")
        words += spoken_words(fields["对白"])
    declared = re.search(r"^分组：[^\n]*[｜|]\s*(\d+)\s*镜\s*$", prompt, re.M)
    if not current and (not declared or int(declared[1]) != len(model)):
        raise ValueError("Prompt group declaration has the wrong shot count")
    if words > MAX_ENGLISH_WORDS:
        raise ValueError(f"Group exceeds the {MAX_ENGLISH_WORDS}-word dialogue limit")
    if len(model) == 19:
        validate_nineteen_exception(record, words, positions)
    check_tier(record, tier, words, len(model), old=old)
    if not old:
        check_playback(prompt, len(model))
        check_dialogue_map(record, model, words, tier, segments=model_ranges if current else None)
    check_manifest(root, files)
    return words


def validate_zip(zip_path: Path, root: Path) -> None:
    with ZipFile(zip_path) as archive:
        names = [info.filename for info in archive.infolist()]
        if len(set(names)) != len(names) or any(not safe_path(name) for name in names):
            raise ValueError("ZIP contains duplicate, unsafe or temporary paths")
        if damaged := archive.testzip():
            raise ValueError(f"Bad ZIP CRC: {damaged}")
        members = [info for info in archive.infolist() if not info.is_dir()]
        prefix = root.name + "/"
        wrapped = bool(members) and all(info.filename.startswith(prefix) for info in members)
        indexes = {(i.filename.removeprefix(prefix) if wrapped else i.filename): i for i in members}
        expected = {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
        if expected.keys() != indexes.keys():
            raise ValueError("ZIP members do not match the validated directory")
        for name, path in expected.items():
            with archive.open(indexes[name]) as stream, path.open("rb") as local:
                if hashlib.file_digest(stream, "sha256").digest() != hashlib.file_digest(local, "sha256").digest():
                    raise ValueError(f"ZIP data differs from audited file: {name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--tier", choices=TIERS, default="standard",
                        help="Must match the planning tier and the production record")
    parser.add_argument("--review-1026", action="store_true",
                        help="Review 1.0.26 with per-panel headings, playback and dialogue checks")
    parser.add_argument("--review-previous", action="store_true",
                        help="Review a pre-1.0.26 package with current shot headers, including shared scenes")
    parser.add_argument("--legacy-prompt", action="store_true",
                        help="Review an older package using its previous prompt and upload-declaration requirements")
    parser.add_argument("--seven-fields", action="store_true",
                        help="Validate the optional seven-field template in both TXT files")
    parser.add_argument("--review-old-record", action="store_true",
                        help="Inspect a pre-1.0.25 record missing the source comparison. Not for new deliveries.")
    args = parser.parse_args()
    try:
        words = validate(args.delivery, legacy_prompt=args.legacy_prompt, seven_fields=args.seven_fields,
                         review_old_record=args.review_old_record, review_previous=args.review_previous,
                         tier=args.tier, review_1026=args.review_1026)
        if args.zip is not None:
            validate_zip(args.zip, args.delivery)
    except (OSError, ValueError, BadZipFile, SyntaxError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    if args.review_old_record or args.legacy_prompt or args.review_previous or args.review_1026:
        print("仅复查旧包结构，不代表通过新版原分镜一致性验收。")
    else:
        print("原分镜复核记录覆盖已检查。图文是否忠实于原镜，须另行读稿看图核实。")
    print(f"PASS: SD2.5 package structure, {TIERS[args.tier]}, {words} spoken words, images, references, SHA"
          + (", ZIP CRC and member hashes." if args.zip else "."))


if __name__ == "__main__":
    main()
