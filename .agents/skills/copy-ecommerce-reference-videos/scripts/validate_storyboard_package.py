#!/usr/bin/env python3
"""Validate ecommerce reference-video storyboard delivery packages."""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageStat


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
SD2_FILENAME = "SD2_prompt.txt"
TEMPORARY_SUFFIXES = {".writing", ".tmp", ".part", ".download"}

FORBIDDEN_ENGLISH_HEADINGS = re.compile(
    r"^(GROUP|SOURCE RANGE|PANEL COUNT|FORMAT|CONTINUITY LOCK|PANEL|TIME|"
    r"SHOT SIZE|CAMERA ANGLE|CAMERA MOVEMENT|IMAGE / ACTION|"
    r"CHARACTER POSITIONS|DIALOGUE CN|DIALOGUE EN|SOUND|CONTINUITY|"
    r"MODEL CONSTRAINTS|ASSET MANIFEST|NEGATIVE / DO NOT)\s*:?",
    re.MULTILINE,
)

REQUIRED_CHINESE_FIELDS = (
    "分组", "覆盖段落", "格数", "画面格式", "故事板文件数", "连续性锁定", "分镜", "时间码",
    "景别", "机位/角度", "运镜", "画面/事件", "人物站位", "对白", "声音",
    "连续性", "视频模型约束", "人物资产核对", "资产清单", "产品资产",
)


def is_16_9(width: int, height: int, tolerance: float = 0.006) -> bool:
    return height > 0 and abs((width / height) - (16 / 9)) <= tolerance


def is_9_16(width: int, height: int, tolerance: float = 0.006) -> bool:
    return height > 0 and abs((width / height) - (9 / 16)) <= tolerance


STORYBOARD_FORMATS = {
    "9:16": (is_9_16, 1080, 1920),
    "16:9": (is_16_9, 1920, 1080),
}


def declared_storyboard_ratio(text: str) -> str:
    formats = re.findall(r"^画面格式[ \t]*[：:]([^\r\n]*)", text, re.MULTILINE)
    ratios = {
        f"{width}:{height}"
        for format_line in formats
        for width, height in re.findall(r"(\d+)\s*[：:]\s*(\d+)", format_line)
    }
    if not ratios:
        # Older packs implied the only supported orientation, 9:16.
        return "9:16"
    if len(ratios) == 1 and ratios.issubset(STORYBOARD_FORMATS):
        return ratios.pop()
    raise ValueError("画面格式 must specify one supported ratio: 9:16 or 16:9")


def looks_grayscale(image: Image.Image, tolerance: float = 1.5) -> bool:
    stat = ImageStat.Stat(image.convert("RGB"))
    return max(stat.mean) - min(stat.mean) <= tolerance


def field_values(text: str, name: str) -> list[str]:
    pattern = rf"^{re.escape(name)}[ \t]*[：:]([^\r\n]*)"
    return [value.strip() for value in re.findall(pattern, text, re.MULTILINE)]


def validate_sd2(
    prompt: str, source: str, images: list[Path], storyboards: list[Path], ratio: str | None
) -> list[str]:
    errors = []
    header = re.split(r"^分镜编号[ \t]*[：:]", prompt, maxsplit=1, flags=re.MULTILINE)[0]
    bindings = re.findall(r"^@图(\d+)[（(]([^）)\r\n]+)[）)]([^\r\n]*)", header, re.MULTILINE)
    identifiers = [int(number) for number, _, _ in bindings]
    names = [name for _, name, _ in bindings]
    if identifiers != list(range(1, len(images) + 1)) or sorted(names) != sorted(p.name for p in images):
        errors.append("SD2 upload list must bind every group image once with consecutive @图 numbers")
    if not names or len(storyboards) != 1 or names[0] != storyboards[0].name:
        errors.append("SD2 @图1 must bind the actual storyboard filename")
    if any(not use.strip() for _, _, use in bindings):
        errors.append("SD2 upload bindings must describe how each image is used")
    references = {int(number) for number in re.findall(r"@图(\d+)", prompt)}
    if references.difference(identifiers):
        errors.append("SD2 prompt refers to an unbound image number")
    if field_values(prompt, "分组") != field_values(source, "分组"):
        errors.append("SD2 分组 must match the production TXT")
    if ratio:
        try:
            prompt_ratio = declared_storyboard_ratio(header)
        except ValueError:
            prompt_ratio = None
        if not field_values(header, "画面格式") or prompt_ratio != ratio:
            errors.append("SD2 画面格式 must match the production TXT ratio")

    shot_ids = re.findall(r"^分镜[ \t：:]+([^\r\n]+)", source, re.MULTILINE)
    prompt_ids = field_values(prompt, "分镜编号")
    if not prompt_ids or prompt_ids != [shot.strip() for shot in shot_ids]:
        errors.append("SD2 shot IDs and order must match the production TXT")
    for name in ("人物数量限制", "对白"):
        values = field_values(prompt, name)
        if len(values) != len(prompt_ids) or not all(values) or values != field_values(source, name):
            errors.append(f"SD2 {name} must match the production TXT for every shot")
    return errors


def validate(root: Path, *, require_sd2: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not root.is_dir():
        return [f"Not a directory: {root}"], warnings

    groups = sorted(path for path in root.iterdir() if path.is_dir() and path.name.startswith("SB"))
    if not groups:
        errors.append("No SBxx_* group directories found")
    if not (root / "README.txt").is_file():
        warnings.append("Top-level README.txt is missing")

    for path in root.rglob("*"):
        if path.is_file() and (
            path.suffix.lower() in TEMPORARY_SUFFIXES or path.name.startswith(".~")
        ):
            errors.append(
                f"Temporary or unfinished file must not be packaged: {path.relative_to(root)}"
            )

    delivery_ratios: set[str] = set()
    for group in groups:
        images = sorted(path for path in group.iterdir() if path.suffix.lower() in IMAGE_EXTENSIONS)
        texts = {
            path: path.read_text(encoding="utf-8-sig", errors="replace")
            for path in sorted(group.glob("*.txt"))
            if path.name != SD2_FILENAME
        }
        group_ratios: set[str] = set()
        for path, content in texts.items():
            try:
                group_ratios.add(declared_storyboard_ratio(content))
            except ValueError as exc:
                errors.append(f"{group.name}/{path.name}: {exc}")
        if len(group_ratios) > 1:
            errors.append(f"{group.name}: group TXT files disagree on the storyboard ratio")
        delivery_ratios.update(group_ratios)
        ratio = next(iter(group_ratios)) if len(group_ratios) == 1 else None
        storyboards = [path for path in images if "storyboard" in path.name.lower()]
        characters = [path for path in images if "character" in path.name.lower() or "kyle" in path.name.lower()]
        products = [path for path in images if "product" in path.name.lower()]

        if not storyboards:
            errors.append(f"{group.name}: composite storyboard sheet is missing")
        elif len(storyboards) != 1:
            errors.append(
                f"{group.name}: found {len(storyboards)} storyboard images; "
                "all panels must be combined into exactly one storyboard sheet"
            )
        elif "sheet" not in storyboards[0].name.lower():
            errors.append(
                f"{group.name}/{storyboards[0].name}: composite storyboard filename "
                "must include 'sheet'"
            )
        if not texts:
            errors.append(f"{group.name}: per-group TXT is missing")

        prompt_path = group / SD2_FILENAME
        if prompt_path.is_file():
            if len(texts) != 1:
                errors.append(f"{group.name}: SD2 requires one authoritative production TXT")
            else:
                prompt = prompt_path.read_text(encoding="utf-8-sig", errors="replace")
                source = next(iter(texts.values()))
                errors.extend(
                    f"{group.name}/{SD2_FILENAME}: {error}"
                    for error in validate_sd2(prompt, source, images, storyboards, ratio)
                )
        elif require_sd2 or any(field_values(text, "SD2提示词") for text in texts.values()):
            errors.append(f"{group.name}: {SD2_FILENAME} is missing")

        for path in images:
            try:
                with Image.open(path) as image:
                    width, height = image.size
                    if path in storyboards:
                        if ratio:
                            matches_ratio, min_width, min_height = STORYBOARD_FORMATS[ratio]
                            if not matches_ratio(width, height):
                                errors.append(
                                    f"{group.name}/{path.name}: {width}x{height} is not {ratio}"
                                )
                            if width < min_width or height < min_height:
                                errors.append(
                                    f"{group.name}/{path.name}: {ratio} storyboard must be "
                                    f"at least {min_width}x{min_height}"
                                )
                            ratio_suffix = re.search(r"_(\d+)x(\d+)$", path.stem, re.IGNORECASE)
                            if ratio_suffix and ":".join(ratio_suffix.groups()) != ratio:
                                errors.append(
                                    f"{group.name}/{path.name}: filename ratio does not "
                                    f"match TXT 画面格式 {ratio}"
                                )
                        if looks_grayscale(image):
                            errors.append(
                                f"{group.name}/{path.name}: storyboard must be full color"
                            )
                    elif not is_16_9(width, height):
                        errors.append(
                            f"{group.name}/{path.name}: asset image {width}x{height} is not 16:9"
                        )
                    # Force full pixel decoding so truncated PNG/JPEG data is
                    # rejected instead of passing on header dimensions alone.
                    image.load()
            except Exception as exc:
                errors.append(f"{group.name}/{path.name}: unreadable image ({exc})")

        for path in characters:
            try:
                with Image.open(path) as image:
                    if not is_16_9(*image.size):
                        errors.append(f"{group.name}/{path.name}: character sheet must be 16:9")
            except Exception:
                pass

        combined_character_files = [
            path for path in characters
            if "other_characters" in path.name.lower()
            or "combined_characters" in path.name.lower()
        ]
        for path in combined_character_files:
            errors.append(
                f"{group.name}/{path.name}: use one separate turnaround image per character"
            )

        for path, content in texts.items():
            english_heading = FORBIDDEN_ENGLISH_HEADINGS.search(content)
            if english_heading:
                errors.append(
                    f"{group.name}/{path.name}: English production heading is not allowed "
                    f"({english_heading.group(1)})"
                )
            if "中文对白" in content or "英文对白" in content:
                errors.append(
                    f"{group.name}/{path.name}: use one 对白 field and preserve the source language"
                )
            for field in REQUIRED_CHINESE_FIELDS:
                if field not in content:
                    errors.append(f"{group.name}/{path.name}: missing Chinese field {field}")

            declared_match = re.search(r"格数\s*[：:]\s*(\d+)", content)
            storyboard_file_match = re.search(
                r"故事板文件数\s*[：:]\s*(\d+)", content
            )
            if storyboard_file_match and int(storyboard_file_match.group(1)) != 1:
                errors.append(
                    f"{group.name}/{path.name}: 故事板文件数 must be 1"
                )
            panel_count = len(re.findall(r"^分镜(?:\s|[：:])", content, flags=re.MULTILINE))
            if declared_match and int(declared_match.group(1)) != panel_count:
                errors.append(
                    f"{group.name}/{path.name}: declared {declared_match.group(1)} panels "
                    f"but found {panel_count} panel records"
                )
            if len(storyboards) == 1:
                filename_panel_match = re.search(
                    r"(\d+)panel", storyboards[0].name, flags=re.IGNORECASE
                )
                if not filename_panel_match:
                    errors.append(
                        f"{group.name}/{storyboards[0].name}: storyboard sheet filename "
                        "must declare the combined panel count, such as 6panel"
                    )
                elif int(filename_panel_match.group(1)) != panel_count:
                    errors.append(
                        f"{group.name}/{storyboards[0].name}: filename declares "
                        f"{filename_panel_match.group(1)} panels but TXT contains {panel_count}"
                    )
            if panel_count > 10:
                errors.append(
                    f"{group.name}/{path.name}: {panel_count} panels exceed the 10-panel maximum"
                )

            dialogue_values = re.findall(
                r"^对白\s*[：:]\s*(.+?)\s*$", content, flags=re.MULTILINE
            )
            has_dialogue = any(
                value not in {"无", "None", "NONE"} for value in dialogue_values
            )
            if has_dialogue and panel_count > 6:
                errors.append(
                    f"{group.name}/{path.name}: dialogue group has {panel_count} panels; maximum is 6"
                )

            product_match = re.search(
                r"^\s*-?\s*产品资产\s*[：:]\s*(.*?)\s*$",
                content,
                flags=re.MULTILINE,
            )
            if product_match:
                product_value = product_match.group(1).strip()
                has_product = product_value not in {"无", "None", "NONE", "无。"}
                if has_product and len(products) != 1:
                    errors.append(
                        f"{group.name}: TXT declares product assets but found {len(products)} "
                        "product images; provide exactly one standalone combined 16:9 product sheet"
                    )
                if not has_product and products:
                    errors.append(
                        f"{group.name}: TXT declares 产品资产：无 but product image files are present"
                    )
    if len(delivery_ratios) > 1:
        errors.append("All groups in one delivery must use the same storyboard ratio")
    return errors, warnings


def validate_zip(zip_path: Path) -> list[str]:
    if not zip_path.is_file():
        return [f"ZIP not found: {zip_path}"]
    try:
        with zipfile.ZipFile(zip_path) as archive:
            for info in archive.infolist():
                member = Path(info.filename)
                if member.is_absolute() or ".." in member.parts:
                    return [f"ZIP contains unsafe path: {info.filename}"]
                if (
                    member.suffix.lower() in TEMPORARY_SUFFIXES
                    or member.name.startswith(".~")
                ):
                    return [
                        f"ZIP contains temporary or unfinished file: {info.filename}"
                    ]
            bad_member = archive.testzip()
            return [f"ZIP contains a corrupt member: {bad_member}"] if bad_member else []
    except zipfile.BadZipFile:
        return [f"Invalid ZIP file: {zip_path}"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("delivery", type=Path, help="Top-level delivery directory")
    parser.add_argument("--zip", dest="zip_path", type=Path, help="Optional ZIP to test")
    parser.add_argument("--require-sd2", action="store_true", help="Require an SD2 prompt in every group")
    args = parser.parse_args()

    errors, warnings = validate(args.delivery.resolve(), require_sd2=args.require_sd2)
    if args.zip_path:
        errors.extend(validate_zip(args.zip_path.resolve()))
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    print(f"RESULT: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
