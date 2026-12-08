"""Regression fixtures for strict TXT checks; synthetic images are not deliverables."""
import importlib.util
import re
import tempfile
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from shutil import copytree, rmtree

import numpy as np
from PIL import Image, ImageDraw

from plan_english_dialogue import plan_dialogue

spec = importlib.util.spec_from_file_location('validator', Path(__file__).with_name('validate_storyboard_package.py'))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'delivery'
        self.group = self.root / 'SB01'
        self.group.mkdir(parents=True)
        (self.root / 'README.txt').write_text('Regression fixture only', encoding='utf-8')
        y, x = np.indices((90, 160))
        self.color = Image.fromarray(np.stack(((x*3)%256, (y*5)%256, ((x+y)*7)%256), axis=2).astype('uint8'))
        self.mono = Image.fromarray(((x+y)%2*255).astype('uint8'))
        for kind in ('main', 'reverse', 'details'):
            self.color.save(self.group / f'scene_测试场景_{kind}_16x9.png')
        self.mono.save(self.group / 'storyboard_8panel_bw_16x9.png')
        self.approved = Path(self.tmp.name) / 'approved-fixture-images'
        self.approved.mkdir()
        for asset in self.group.glob('scene_*'):
            (self.approved / asset.name).write_bytes(asset.read_bytes())
        self.text = self.build_text()
        self.txt = self.group / 'SB01_shot_details.txt'
        self.sd2 = self.group / 'SD2_prompt.txt'

    def build_text(self, count=8, dialogue='short', tail=False):
        header = {
            '分组': 'SB01', '分组状态': '整集尾组' if tail else '常规',
            '覆盖段落': 'fixture', '视频任务时长': '待剪辑',
            '对白规格': {'short':'1-2句短对白','heavy':'三句以上或长对白','silent':'无对白'}[dialogue],
            '格数': str(count), '画面格式': '16:9 彩色视频',
            '本组进入状态':'等待','本组退出状态':'结束','连续性锁定':'不变',
            '视频上色约束':'彩色参考上色，禁止黑白',
            '视频文字约束':'禁止中文，仅英文与通用符号',
            '人物判定':'纯场景，无角色型实体','武器轴线核对':'无',
            '人物资产表':'无',
            '对白保全核对':'无对白' if dialogue=='silent' else 'D001对应01，D002对应02，D003对应03',
            '镜头节奏核对':'不同机位','空间合理性核对':'无人物',
            '群像差异化核对':'无群像','追击节奏核对':'无追击',
            '场景资产模式':'常规','场景清单':'测试场景',
            '补充正打核对':'\n- 测试场景 | scene_测试场景_main_16x9.png | 测试镜头仅中近景，缺入口整体关系',
            '场景身份判定':'测试场景 | approved-fixture-images | 同一测试空间，机位变化不增加地点',
            '场景局部对应表':'\n'+'\n'.join(f'- SB01-{i+1:02} | scene_测试场景_details_16x9.png | 局部{i+1:02} | 测试场景 | 第{i+1}镜实际机位净板' for i in range(count)),
            '资产清单':'故事板与场景',
        }
        if tail: header['尾组说明']='整集在此结束，无下一批，剩余有效镜头按实际交付'
        text=''.join(f'{k}：{value}\n' for k,value in header.items())
        for i in range(count):
            text+=f'分镜：{i+1:02}\n'
            for field in ('时间码','景别','机位/角度','运镜','画面/事件','人物站位','本格新增叙事功能','情绪/表演','环境威胁/视觉副线','机位空间','可见范围','动作起止','声源位置','声音','连续性','视频模型约束'):
                text+=field+'：具体测试说明\n'
            text+='唯一角色数量锁定：无\n'
            speaking = i < (3 if dialogue=='heavy' else 1 if dialogue=='short' else 0)
            text += (f'对白编号：D{i+1:03}\n对白衔接：D{i+1:03}=首说\n对白：凯尔：“Move.”\n' if speaking else '对白编号：无\n对白衔接：无\n对白：无\n')
        return text

    def bind_prompt(self, text, prompt):
        def kind(p):
            name = p.name
            return 0 if "storyboard" in name else 3 if name.startswith("scene_") or "_scene_" in name else 2 if "props" in name else 1
        paths = sorted(self.group.glob("*.png"), key=lambda p: (kind(p), p.name))
        uploads = {p.name: idx for idx, p in enumerate(paths, 1)}
        upload_lines, first = [], 1
        pages = [p for p in paths if kind(p) == 0]
        for path in paths:
            purpose = "测试用"
            if path in pages and len(pages) > 1:
                found = re.search(r"(\d+)panel", path.name)
                if found:
                    last = first + int(found[1]) - 1
                    purpose = f"格号{first:02}–{last:02}"
                    first = last + 1
            upload_lines.append(f"@图{uploads[path.name]}（{path.name}） {purpose}")
        head, rest = prompt.split("\n", 1)
        prompt = head + "\n按故事板格号硬切。\n" + "\n".join(upload_lines) + "\n" + rest
        mapping = {}
        for row in (v.read_field_block(text, "场景局部对应表") or "").splitlines():
            fields = [part.strip() for part in row.lstrip("- ").split("|")]
            if len(fields) == 5:
                shot, name, slot, place, _ = fields
                mapping[shot] = (name, slot, place)
        blocks = prompt.split("分镜编号：")
        for index, shot in enumerate(blocks[1:], 1):
            shot_id = shot.splitlines()[0]
            if shot_id in mapping:
                name, slot, place = mapping[shot_id]
                if name in uploads:
                    blocks[index] = shot.replace("场景/环境：测试场景", f"场景/环境：@图{uploads[name]} | {slot} | {place}", 1)
        return "分镜编号：".join(blocks)

    def build_sd2(self, count=8, dialogue='short', production=None):
        text='分组：SB01\n场景/总体状态：测试场景，固定状态\n公共限制：不克隆角色；保持轴线\n'
        text+='视频上色约束：按彩色资产上色，禁止黑白、灰度或线稿成片帧。\n'
        text+='视频文字约束：禁止成片中文，仅允许英文或通用符号。\n'
        for i in range(count):
            speaking = i < (3 if dialogue=='heavy' else 1 if dialogue=='short' else 0)
            text += f'分镜编号：SB01-{i+1:02}\n'
            text += '景别：中景\n机位/角度：平视侧前\n人物数量限制：无\n人物位置：无人物\n'
            text += '动作：环境状态变化\n运镜：固定\n场景/环境：测试场景\n'
            text += ('对白：凯尔：“Move.”\n' if speaking else '对白：无\n')
            text += '声音/音效：环境声\n本镜必要限制：无\n'
        production = self.build_text(count, dialogue) if production is None else production
        return self.bind_prompt(production, text)

    def reuse_ledger(self):
        rows=[]
        for asset in sorted(self.group.glob('*.png')):
            if not any(token in asset.name for token in ('scene_', 'props', 'protagonist', 'main_characters', 'mixed_characters', 'other_characters')):
                continue
            original=self.approved/asset.name
            if original.is_file():
                rows.append(f'- {asset.name} | 直接复用 | {original} | 仅测试：原PNG完整匹配，直接复制')
            else:
                rows.append(f'- {asset.name} | 新生成 | 无 | 仅测试：按指定文件类别构造合成fixture')
        return '资产复用核对：\n'+'\n'.join(rows)+'\n'

    def check(self, text=None, legacy=False, sd2_text=None, add_ledger=True, add_budget=True, add_review=True):
        use_text = self.text if text is None else text
        if add_ledger and '资产复用核对：' not in use_text:
            use_text=use_text.replace('资产清单：',self.reuse_ledger()+'资产清单：',1)
        use_text=use_text.rstrip()+'\n'
        images=sorted(self.group.glob('*.png'))
        if add_budget and '图片预算核对：' not in use_text:
            new_pairs=sum(any(token in image.name for token in ('main_characters','mixed_characters')) and not (self.approved/image.name).exists() for image in images)
            before=len(images)+new_pairs
            use_text+=f'图片预算核对：初始={before}；道具后={before}；配角后={before}；主角后={len(images)}；场景后={len(images)}；故事板后={len(images)}；最终={len(images)}；说明=合成测试的图片槽位声明，真实合并可读性需人工核对\n'
        if add_review and '图像验收记录：' not in use_text:
            use_text+='图像验收记录：\n'
            for image in images:
                with Image.open(image) as im:
                    use_text+=f'- {image.name} | {im.width}x{im.height} | 合成测试fixture，仅核文件尺寸，不代表生产画质验收\n'
        self.txt.write_text(use_text, encoding='utf-8')
        m = __import__('re').search(r'^格数：(\d+)', use_text, __import__('re').MULTILINE)
        count = int(m.group(1)) if m else 8
        if '对白规格：三句以上或长对白' in use_text:
            dialogue='heavy'
        elif '对白规格：无对白' in use_text:
            dialogue='silent'
        else:
            dialogue='short'
        if sd2_text is None:
            sd2_text = self.build_sd2(count, dialogue, production=use_text)
            # Fixture prompts inherit audible source fragments, including continuations.
            source = __import__('re').split(r'^分镜(?:\s|[：:])',use_text,flags=__import__('re').MULTILINE)[1:]
            prompts = sd2_text.split('分镜编号：')
            for i,rec in enumerate(source):
                for source_field,prompt_field in (('对白','对白'),('唯一角色数量锁定','人物数量限制')):
                    match=__import__('re').search(r'^'+source_field+r'：(.*)$',rec,__import__('re').MULTILINE)
                    if match:
                        prompts[i+1]=__import__('re').sub(r'^'+prompt_field+r'：.*$',prompt_field+'：'+match.group(1),prompts[i+1],flags=__import__('re').MULTILINE)
            sd2_text='分镜编号：'.join(prompts)
        self.sd2.write_text(sd2_text, encoding='utf-8')
        return v.validate(self.root, allow_legacy=legacy)[0]

    def storyboards(self, counts):
        for f in self.group.glob('storyboard*'): f.unlink()
        counts=[sum(counts)]
        for index,count in enumerate(counts):
            self.mono.save(self.group / f'storyboard_{index}_{count}panel_bw_16x9.png')

    def test_strict_upload_bindings(self):
        good = self.build_sd2()
        self.assertEqual(self.check(sd2_text=good), [])
        cases = [
            (re.sub(r"^@图.*\n", "", good, flags=re.M), "missing @图 upload list"),
            (re.sub(r"^(@图1（).*?(）)", r"\1missing.png\2", good, count=1, flags=re.M), "unknown:"),
            (good.replace("@图2（", "@图1（", 1), "continuous, unique and ordered"),
            (good.replace(" | 局部01 | ", " | 局部99 | ", 1), "differs from 场景局部对应表"),
            (re.sub(r"^场景/环境：@图[0-9]+", "场景/环境：@图1", good, count=1, flags=re.M), "differs from 场景局部对应表"),
        ]
        wrong_order = re.sub(r"^@图(1|2)（([^\n]+)）(.+)$",
                             lambda m: "@图"+m[1]+"（"+re.findall(r"^@图" + ("2" if m[1]=="1" else "1") + r"（([^\n]+)）", good, re.M)[0]+"）"+m[3],
                             good, flags=re.M)
        cases.append((wrong_order, "storyboard pages first"))
        for bad, message in cases:
            with self.subTest(message=message):
                self.assertTrue(any(message in e for e in self.check(sd2_text=bad)))
        self.assertEqual(self.check(sd2_text=cases[0][0], legacy=True), [])

    def test_baseline(self): self.assertEqual(self.check(), [])

    def test_required_missing_and_empty(self):
        for field in ('分组状态','对白编号','对白衔接'):
            for empty in (False,True):
                with self.subTest(field=field,empty=empty):
                    lines=[]
                    for line in self.text.splitlines():
                        if line.startswith(field+'：'):
                            if empty: lines.append(field+'：')
                        else: lines.append(line)
                    self.assertTrue(any(field in e for e in self.check('\n'.join(lines))))

    def test_silent_explicit_none(self):
        bad=self.text.replace('对白编号：无','对白编号：D099',1)
        self.assertTrue(any('silent panel' in e for e in self.check(bad)))

    def test_explicit_legacy(self):
        old='\n'.join(line for line in self.text.splitlines() if not line.startswith(('分组状态：','对白编号：','对白衔接：')))
        self.assertTrue(self.check(old))
        self.assertEqual(self.check(old,legacy=True),[])

    def test_cli_legacy_is_explicit(self):
        old='\n'.join(line for line in self.text.splitlines() if not line.startswith(('分组状态：','对白编号：','对白衔接：')))
        self.check(old)
        cmd=[sys.executable,str(Path(__file__).with_name('validate_storyboard_package.py')),str(self.root)]
        strict=subprocess.run(cmd,capture_output=True,text=True)
        legacy=subprocess.run(cmd+['--allow-legacy'],capture_output=True,text=True)
        self.assertEqual(strict.returncode,1)
        self.assertEqual(legacy.returncode,0)

    def test_partial_ids_not_downgraded(self):
        bad=self.text.replace('对白衔接：D001=首说\n','')
        self.assertTrue(self.check(bad,legacy=True))

    def test_negative_hud(self):
        for value in ('本组没有界面和HUD','无HUD或界面','禁止出现HUD界面','HUD不存在','HUD：无','HUD: none','该镜无界面和HUD','画面未包含HUD','HUD没有显示','No HUD','without HUD'):
            with self.subTest(value=value):
                self.assertEqual(self.check(self.text.replace('资产清单：故事板与场景','资产清单：故事板与场景；'+value)),[])

    def test_real_hud_in_visual_or_assets(self):
        for field in ('画面/事件','可见范围','视频模型约束','资产清单'):
            with self.subTest(field=field):
                text=self.text.replace(field+'：',field+'：终端HUD界面亮起；',1)
                self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))

    def test_negative_does_not_hide_positive(self):
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：没有HUD，但终端界面亮起',1)
        self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))

    def test_hud_asset_and_generic_constraints(self):
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：HUD界面显示扫描结果',1)
        self.color.save(self.group/'props_hud_扫描界面_16x9.png')
        self.assertEqual(self.check(text),[])
        self.assertEqual(self.check(self.text.replace('视频文字约束：','视频文字约束：HUD界面仅英文；')),[])

    def test_physical_props_do_not_automatically_cover_hud(self):
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：HUD界面显示扫描结果',1)
        self.color.save(self.group/'props_枪械_16x9.png')
        self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))
        text=text.replace('资产清单：故事板与场景','资产清单：props_枪械_16x9.png包含枪械及扫描HUD界面')
        self.assertEqual(self.check(text),[])

    def test_pending_hud_does_not_cover_with_unrelated_props(self):
        self.color.save(self.group/'props_枪械_16x9.png')
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：HUD显示扫描结果',1).replace('资产清单：故事板与场景','资产清单：故事板与场景；HUD待补')
        self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))

    def test_english_interface_is_visible_ui(self):
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：Terminal interface lights up',1)
        self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))

    def test_negation_of_other_subject_does_not_hide_hud(self):
        text=self.text.replace('画面/事件：具体测试说明','画面/事件：没有人物遮挡HUD',1)
        self.assertTrue(any('HUD/UI appears' in e for e in self.check(text)))

    def test_bom_first_mode(self):
        for f in self.group.glob('scene_*'): f.unlink()
        self.color.save(self.group/'scene_多场景局部_details_01_16x9.png')
        text='场景资产模式：多场景局部\n'+self.text.replace('场景资产模式：常规\n','').replace('场景清单：测试场景','场景清单：场景甲；场景乙')
        for i in range(8):
            old=f'- SB01-{i+1:02} | scene_测试场景_details_16x9.png | 局部{i+1:02} | 测试场景 | 第{i+1}镜实际机位净板'
            new=f'- SB01-{i+1:02} | scene_多场景局部_details_01_16x9.png | 局部{i+1:02} | '+('场景甲' if i==0 else '场景乙')+f' | 第{i+1}镜实际机位净板'
            text=text.replace(old,new)
        text = re.sub(r'补充正打核对：\n- 测试场景[^\n]*\n', '', text)
        self.assertEqual(self.check(text),[])
        self.assertEqual(self.check('\ufeff'+text),[])

    def test_bom_first_status(self):
        text=self.text.replace('分组状态：常规\n','')
        self.assertEqual(self.check('\ufeff分组状态：常规\n'+text),[])

    def test_short_heavy_silent_and_tail_regression(self):
        for count,dialogue,tail,boards in ((8,'short',False,[8]),(6,'heavy',False,[6]),(10,'silent',False,[6,4]),(6,'short',True,[6])):
            with self.subTest(count=count,dialogue=dialogue,tail=tail):
                self.storyboards(boards)
                self.assertEqual(self.check(self.build_text(count,dialogue,tail)),[])
        self.storyboards([3])
        self.assertTrue(self.check(self.build_text(3,'short',False)))

    def test_continuation_and_quoted_semicolon(self):
        text=self.text.replace('对白编号：无\n对白衔接：无\n对白：无', '对白编号：D001\n对白衔接：D001=续说\n对白：凯尔：“Stay; move.”',1)
        self.assertEqual(self.check(text),[])
        self.assertTrue(self.check(text.replace('D001=续说','D001=首说')))

    def test_english_capacity_counts_all_spoken_fragments(self):
        text = self.text.replace(
            '对白编号：无\n对白衔接：无\n对白：无',
            '对白编号：D001\n对白衔接：D001=续说\n对白：凯尔：“Stay near.”',
            1,
        )
        text = text.replace('声音：具体测试说明', '声音：屏幕显示 ' + 'not spoken ' * 60, 1)
        for total in (59, 60, 61, 75):
            with self.subTest(total=total):
                lead = " ".join(["Wait"] * (total - 7) + ["can’t", "would've", "SEEK‑03", "3.5", "naïve"])
                errors = self.check(text.replace("Move.", lead + ".", 1))
                if total <= 60:
                    self.assertEqual(errors, [])
                else:
                    self.assertTrue(any(f"{total} spoken English words" in error for error in errors), errors)

    def test_duplicate_dialogue_fields_cannot_bypass_capacity_check(self):
        extra = '对白：佐伊：“' + 'go ' * 61 + '.”\n'
        production = self.text.replace('对白：凯尔：“Move.”\n', '对白：凯尔：“Move.”\n' + extra, 1)
        self.assertTrue(any('must have only one 对白' in error for error in self.check(production)))
        sd2 = self.build_sd2().replace('对白：凯尔：“Move.”\n', '对白：凯尔：“Move.”\n' + extra, 1)
        self.assertTrue(any('must have only one 对白' in error for error in self.check(sd2_text=sd2)))

    def test_documented_capacity_split_does_not_require_tail(self):
        self.storyboards([6])
        base = self.build_text(6, "short").replace('分组状态：常规', '分组状态：对白容量拆组')
        note = '对白容量拆组说明：75 | D001后切，下一镜切换地点且无法重排'
        self.assertEqual(self.check(base.replace('格数：6', note + '\n格数：6')), [])
        for bad in (base, base.replace('格数：6', note.replace('75', '60') + '\n格数：6')):
            self.assertTrue(any('documented over-cap' in error for error in self.check(bad)))
        self.storyboards([5])
        small = self.build_text(5, "short").replace('分组状态：常规', '分组状态：对白容量拆组\n' + note)
        self.assertTrue(any('at least 6' in e for e in self.check(small)))
        self.storyboards([6])
        silent = self.build_text(6, "silent").replace('分组状态：常规', '分组状态：对白容量拆组\n' + note)
        self.assertTrue(any('1–60 spoken English words' in error for error in self.check(silent)))

    def test_legacy_layout_still_enforces_dialogue_capacity(self):
        text = self.text.replace("Move.", " ".join(["Wait"] * 61) + ".", 1)
        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                errors = self.check(text, legacy=legacy)
                self.assertTrue(any('61 spoken English words' in error for error in errors), errors)

    def test_cross_group_fragments_verify_speaker_source_and_offsets(self):
        original = "Hold the gate. I’ll get them through."
        split = original.index("I’ll")
        variants = (
            ("佐伊", "I’ll get them through.", split, original, "speaker differs"),
            ("凯尔", "Hold the gate. I’ll get them through.", split, original, "differ from the declared source span"),
            ("凯尔", "get them through.", original.index("get"), original, "spans overlap/leave a gap"),
            ("凯尔", "I’ll get them across.", split, original.replace("through", "across"), "cross-group source changed"),
            ("凯尔", "I’ll get them through.", split, original, ""),
        )

        def fragment(speaker, spoken, start, end, source, cue):
            row = f'跨组对白原文：\n- D001 | 凯尔 | {start}:{end} | {source}\n'
            return (self.text.replace('对白保全核对：', row + '对白保全核对：D001跨组承接上一组；', 1)
                    .replace('D001=首说', f'D001={cue}', 1)
                    .replace('凯尔：“Move.”', f'{speaker}：“{spoken}”', 1))

        self.check(fragment("凯尔", original[:split].strip(), 0, split, original, "首说"))
        first_group = self.root / "SB99"
        self.group.rename(first_group)
        for path in first_group.glob("*.txt"):
            path.write_text(path.read_text(encoding="utf-8").replace("SB01", "SB99"), encoding="utf-8")

        for speaker, spoken, start, source, expected in variants:
            with self.subTest(expected=expected):
                copytree(first_group, self.group)
                self.check(fragment(speaker, spoken, start, len(source), source, "续说"))
                second_group = self.root / "SB100"
                self.group.rename(second_group)
                for path in second_group.glob("*.txt"):
                    path.write_text(path.read_text(encoding="utf-8").replace("SB01", "SB100"), encoding="utf-8")
                errors = v.validate(self.root)[0]
                if expected:
                    self.assertTrue(any(expected in error for error in errors), errors)
                else:
                    self.assertEqual(errors, [])
                rmtree(second_group)

    def test_pending_handoff_requires_exact_source_and_speaker(self):
        original = "Hold the gate. I’ll get them through."
        split = original.index("I’ll")
        partial = self.text.replace("Move.", original[:split].strip(), 1)
        partial += f"跨组对白原文：\n- D001 | 凯尔 | 0:{split} | {original}\n"
        pending = self.root / "待制作分镜.txt"
        for row in ("D0010 | 凯尔", "D001 | 佐伊", "D001 | 凯尔"):
            with self.subTest(row=row):
                pending.write_text(f"- {row} | {original[split:]}\n", encoding="utf-8")
                errors = self.check(partial)
                if row == "D001 | 凯尔":
                    self.assertEqual(errors, [])
                else:
                    self.assertTrue(any('incomplete source dialogue' in error for error in errors), errors)

    def test_dialogue_planner_keeps_whole_sentences(self):
        def sentence(index, text):
            return {"id": f"D{index}", "speaker": "角色甲", "text": text}

        plan = plan_dialogue([sentence(1, "go " * 29 + "now."), sentence(2, "wait " * 29 + "here."), sentence(3, "Run!")])
        self.assertEqual([group["words"] for group in plan], [60, 1])

        first = " ".join(["Wait"] * 54 + ["here."])
        second = " ".join(["Move"] * 14 + ["now."])
        original = f"{first} {second}"
        boundary = len(first) + 1
        items = [
            dict(sentence(1, original), start=0, end=boundary),
            dict(sentence(1, original), start=boundary, end=len(original)),
        ]
        plan = plan_dialogue(items)
        self.assertEqual([group["words"] for group in plan], [55, 15])
        fragments = [fragment for group in plan for fragment in group["fragments"]]
        self.assertEqual([part["text"] for part in fragments], [first, second])
        self.assertEqual([part["cue"] for part in fragments], ["首说", "续说"])
        self.assertEqual("".join(original[part["start"]:part["end"]] for part in fragments), original)
        self.assertEqual([group["words"] for group in plan_dialogue([sentence(1, first), sentence(2, second)])], [55, 15])

    def test_dialogue_planner_rejects_oversized_sentence_without_truncation(self):
        original = " ".join(["Wait"] * 54 + ["here,"] + ["move"] * 5 + ["now."])
        with self.assertRaisesRegex(ValueError, r"D1 .*one sentence unit has 61 words"):
            plan_dialogue([{"id": "D1", "speaker": "角色甲", "text": original}])

    def test_dialogue_planner_keeps_interruption_in_spoken_order(self):
        first = "I saw it. We need to move."
        split = first.index("We")
        items = [
            {"id": "D1", "speaker": "凯尔", "text": first, "start": 0, "end": split},
            {"id": "D2", "speaker": "佐伊", "text": "What?"},
            {"id": "D1", "speaker": "凯尔", "text": first, "start": split, "end": len(first)},
        ]
        fragments = plan_dialogue(items)[0]["fragments"]
        self.assertEqual([(part["id"], part["cue"], part["text"]) for part in fragments], [
            ("D1", "首说", "I saw it."), ("D2", "首说", "What?"), ("D1", "续说", "We need to move."),
        ])
        self.assertEqual(plan_dialogue(items[2:])[0]["fragments"][0]["cue"], "续说")
        with self.assertRaisesRegex(ValueError, "skipped/repeated"):
            plan_dialogue([*items[:2], dict(items[2], start=0)])

    def test_silent_regular_requires_nine_or_ten(self):
        for count in range(1, 12):
            with self.subTest(count=count):
                self.storyboards([6, 4] if count == 10 else [count])
                errors = self.check(self.build_text(count, 'silent', False))
                grouping_errors = [e for e in errors if 'no-dialogue requires 9–10' in e]
                if count in {9, 10}:
                    self.assertEqual(errors, [])
                else:
                    self.assertTrue(grouping_errors, errors)

    def test_silent_short_tail_requires_documented_episode_end(self):
        for count in range(1, 9):
            with self.subTest(count=count):
                self.storyboards([count])
                text = self.build_text(count, 'silent', True)
                self.assertEqual(bool(self.check(text)), count < 6)
                self.assertTrue(any('requires a concrete 尾组说明' in e for e in self.check(text.replace('尾组说明：整集在此结束，无下一批，剩余有效镜头按实际交付\n', ''))))

    def test_nine_images_and_scene_triplet(self):
        for i in range(6): self.color.save(self.group/f'extra{i}.png')
        self.assertTrue(any('nine-image' in e for e in self.check()))
        for f in self.group.glob('extra*'): f.unlink()
        (self.group/'scene_测试场景_reverse_16x9.png').unlink()
        self.assertEqual(self.check(), [])

    def test_storyboard_color_and_scene_gray(self):
        self.color.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.assertTrue(any('not grayscale' in e for e in self.check()))
        self.mono.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.mono.save(self.group/'scene_测试场景_main_16x9.png')
        self.assertTrue(any('scene is grayscale' in e for e in self.check()))

    def test_sd2_prompt_required_and_separate(self):
        self.assertEqual(self.check(),[])
        self.sd2.unlink()
        errs=v.validate(self.root)[0]
        self.assertTrue(any('SD2_prompt.txt is missing' in e for e in errs))
        bad=self.build_sd2().replace('景别：中景\n','景别：\n',1)
        self.assertTrue(any('requires non-empty 景别' in e for e in self.check(sd2_text=bad)))
        bad=self.build_sd2()+'源镜号：R01\n'
        self.assertTrue(any('archival field 源镜号' in e for e in self.check(sd2_text=bad)))
        for field in ('人物资产表','人物判定','内容类型','打斗节奏依据','动作辅助标注','图片预算核对','场景拼接对应表','图像验收记录','资产复用核对','场景身份判定'):
            self.assertTrue(any('archival field '+field in e for e in self.check(sd2_text=self.build_sd2()+field+'：无\n')))

    def test_main_characters_allowed_below_nine(self):
        text=self.protagonist_fixture(['凯尔','奥伦'],[['凯尔','奥伦']])
        self.assertEqual(self.check(text),[])

    def protagonist_fixture(self, names, allocations, old_pairs=True):
        text=self.text.replace('人物判定：纯场景，无角色型实体','人物判定：按批准篇章主角名单')
        rows=[]
        for index,identities in enumerate(allocations):
            kind='protagonist' if len(identities)==1 else 'main_characters'
            filename=f'{index:02}_{kind}_'+ '与'.join(identities)+'_三视图_16x9.png'
            self.color.save(self.group/filename)
            if len(identities)>1 and old_pairs:
                (self.approved/filename).write_bytes((self.group/filename).read_bytes())
            for identity in identities:
                rows.append(f'- {identity} | 篇章主角 | {filename} | 正侧背全身＋面部特写 | 批准常态')
        # Include missing declared identities to test missing files rather than hide demand.
        for name in names:
            if not any(name in ids for ids in allocations):
                rows.append(f'- {name} | 篇章主角 | protagonist_缺失_{name}.png | 正侧背全身＋面部特写 | 批准常态')
        return text.replace('人物资产表：无','人物资产表：\n'+'\n'.join(rows))

    def test_independent_and_reused_pair_packing_positive(self):
        names=['角色甲','角色乙','角色丙','角色丁','角色戊']
        for count in range(1,6):
            for allocation in ([[n] for n in names[:count]],[names[:count][i:i+2] for i in range(0,count,2)]):
                with self.subTest(count=count,allocation=allocation):
                    for asset in self.group.glob('*三视图*'):asset.unlink()
                    self.assertEqual(self.check(self.protagonist_fixture(names[:count],allocation)),[])

    def test_missing_protagonist_identity_rejected(self):
        text=self.protagonist_fixture(['凯尔','维拉','奥伦','佐伊'],[['凯尔','维拉']])
        self.assertTrue(any('missing or non-character' in e for e in self.check(text)))

    def test_separate_pair_accepted(self):
        text=self.protagonist_fixture(['凯尔','维拉'],[['凯尔'],['维拉']])
        self.assertEqual(self.check(text),[])

    def test_three_on_one_sheet_rejected(self):
        text=self.protagonist_fixture(['凯尔','维拉','奥伦'],[['凯尔','维拉','奥伦']])
        self.assertTrue(any('exactly two' in e for e in self.check(text)))

    def test_character_binding_duplicate_extra_and_missing_file(self):
        text=self.protagonist_fixture(['凯尔','维拉'],[['凯尔','维拉']])
        file=next(self.group.glob('*main_characters*'))
        for bad in (text.replace('- 维拉 |','- 凯尔 |'), text.replace(file.name,'missing_main_characters_凯尔维拉.png'), text.replace('人物资产表：','人物资产表：\n- 奥伦 | 篇章主角 | '+file.name+' | 正侧背全身＋面部特写 | 常态')):
            self.assertTrue(self.check(bad))

    def test_character_table_required_strict_legacy_optional(self):
        old='\n'.join(line for line in self.text.splitlines() if not line.startswith(('人物资产表：','人物判定：')))
        self.assertTrue(any('人物资产表' in e for e in self.check(old)))
        self.assertEqual(self.check(old,legacy=True),[])

    def test_no_entity_cannot_hide_protagonist_asset(self):
        self.color.save(self.group/'protagonist_凯尔_三视图_16x9.png')
        self.assertTrue(any('no character assets' in e for e in self.check()))

    def test_sd2_dialogue_drop_change_and_speaker_rejected(self):
        for replacement in ('无','凯尔：“Stop.”','维拉：“Move.”'):
            with self.subTest(replacement=replacement):
                prompt=self.build_sd2().replace('凯尔：“Move.”',replacement)
                self.assertTrue(any('dialogue/speaker differs' in e for e in self.check(sd2_text=prompt)))

    def test_sd2_unique_and_ordered_shot_ids(self):
        prompt=self.build_sd2()
        for bad in (prompt.replace('SB01-02','SB01-01'),prompt.replace('SB01-02','SB01-99'),prompt.replace('SB01-01','SWAP').replace('SB01-02','SB01-01').replace('SWAP','SB01-02')):
            with self.subTest(bad=bad):self.assertTrue(any('shot IDs' in e for e in self.check(sd2_text=bad)))

    def test_sd2_quantity_mismatch_rejected(self):
        prompt=self.build_sd2().replace('人物数量限制：无','人物数量限制：凯尔×2',1)
        self.assertTrue(any('quantity lock differs' in e for e in self.check(sd2_text=prompt)))

    def test_sd2_globals_missing_repeated_or_empty_rejected(self):
        for field in ('视频上色约束','视频文字约束'):
            for mode in ('missing','empty','repeated'):
                with self.subTest(field=field,mode=mode):
                    prompt=self.build_sd2()
                    lines=prompt.splitlines()
                    value=next(line for line in lines if line.startswith(field+'：'))
                    if mode=='missing':lines.remove(value)
                    if mode=='empty':lines[lines.index(value)]=field+'：'
                    if mode=='repeated':lines.append(value)
                    self.assertTrue(any(field in e for e in self.check(sd2_text='\n'.join(lines))))

    def test_sd2_globals_require_actual_restrictions(self):
        prompt=self.build_sd2().replace('按彩色资产上色，禁止黑白、灰度或线稿成片帧。','使用黑白和彩色画面。').replace('禁止成片中文，仅允许英文或通用符号。','允许中文和英文。')
        errs=self.check(sd2_text=prompt)
        self.assertTrue(any('forbid black-and-white' in e for e in errs))
        self.assertTrue(any('forbid Chinese' in e for e in errs))

    def test_sd2_equivalent_restriction_wording(self):
        prompt=self.build_sd2().replace('禁止黑白','不出现黑白').replace('禁止成片中文','成片不出现中文').replace('本镜必要限制：','连续性限制：')
        self.assertEqual(self.check(sd2_text=prompt),[])

    def test_zip_crc_paths_count_and_content(self):
        self.assertEqual(self.check(),[])
        archive=Path(self.tmp.name)/'delivery.zip'
        with zipfile.ZipFile(archive,'w') as z:
            for f in self.root.rglob('*'):
                if f.is_file(): z.write(f,f.relative_to(self.root).as_posix())
        self.assertEqual(v.validate_zip(archive,self.root),[])
        self.txt.write_text(self.text+'\nChanged',encoding='utf-8')
        self.assertTrue(any('content differs' in e for e in v.validate_zip(archive,self.root)))
        with zipfile.ZipFile(archive,'w') as z: z.writestr('../unsafe.txt','bad')
        self.assertTrue(any('unsafe path' in e for e in v.validate_zip(archive,self.root)))

    def test_production_constraint_equivalence_and_actual_prohibition(self):
        for wording in ('不出现', '不得出现', '不允许出现', '不含'):
            text=self.text.replace('禁止黑白',wording+'黑白').replace('禁止中文',wording+'中文')
            self.assertEqual(self.check(text),[])
        for field, replacement in (
            ('视频上色约束','彩色与黑白交替'),
            ('视频上色约束',''),
            ('视频文字约束','不禁止中文，仅英文'),
            ('视频文字约束',''),
        ):
            lines=[field+'：'+replacement if line.startswith(field+'：') else line for line in self.text.splitlines()]
            self.assertTrue(any(field in e for e in self.check('\n'.join(lines))))

    def test_scene_mapping_missing_merged_or_extra_shots(self):
        first='- SB01-01 | scene_测试场景_details_16x9.png | 局部01 | 测试场景 | 第1镜实际机位净板'
        for bad in (
            self.text.replace(first+'\n',''),
            self.text.replace('SB01-01 |','SB01-01；SB01-02 |',1),
            self.text.replace(first,first+'\n'+first),
            self.text.replace('SB01-01 |','SB01-99 |',1),
        ):
            with self.subTest(bad=bad):
                self.assertTrue(any('场景局部对应表' in e for e in self.check(bad)))

    def test_scene_plate_ids_are_distinct_and_ordered(self):
        for bad in (
            self.text.replace('局部02 |','局部01 |',1),
            self.text.replace('SB01-01 |','SWAP |',1).replace('SB01-02 |','SB01-01 |',1).replace('SWAP |','SB01-02 |',1),
        ):
            self.assertTrue(any('场景局部对应表' in e for e in self.check(bad)))

    def test_scene_mapping_must_bind_actual_details_and_location(self):
        for bad in (
            self.text.replace('scene_测试场景_details_16x9.png |','scene_测试场景_main_16x9.png |',1),
            self.text.replace('scene_测试场景_details_16x9.png |','scene_不存在_details_16x9.png |',1),
            self.text.replace('| 测试场景 | 第1镜','| 另一地点 | 第1镜',1),
            self.text.replace('场景清单：测试场景','场景清单：测试场景；床底',1),
        ):
            self.assertTrue(any('场景局部对应表' in e or '场景清单' in e for e in self.check(bad)))

    def test_compact_mapping_uses_exact_distinct_locations_not_substrings(self):
        filename='scene_多场景局部_details_01_16x9.png'
        self.color.save(self.group/filename)
        text=self.build_text(2,'silent').replace('场景资产模式：常规','场景资产模式：多场景局部').replace('场景清单：测试场景','场景清单：病房；病房走廊')
        text=text.replace('scene_测试场景_details_16x9.png',filename).replace('| 测试场景 |','| 病房走廊 |')
        self.assertTrue(any('exactly cover 场景清单' in e for e in v.scene_mapping_errors(text,[self.group/filename],legacy=False)))
        good=text.replace('局部01 | 病房走廊 |','局部01 | 病房 |',1)
        self.assertEqual(v.scene_mapping_errors(good,[self.group/filename],legacy=False),[])

    def compact_fixture(self):
        for file in self.group.glob('scene_*'):
            file.unlink()
        filename = 'scene_多场景局部_details_01_16x9.png'
        self.color.save(self.group / filename)
        text = self.text.replace('场景资产模式：常规', '场景资产模式：多场景局部')
        text = re.sub(r'补充正打核对：\n- 测试场景[^\n]*\n', '', text)
        text = text.replace('场景清单：测试场景', '场景清单：场景甲；场景乙')
        for index in range(8):
            old = f'- SB01-{index+1:02} | scene_测试场景_details_16x9.png | 局部{index+1:02} | 测试场景 | 第{index+1}镜实际机位净板'
            new = f'- SB01-{index+1:02} | {filename} | 局部{index+1:02} | '+('场景甲' if index < 4 else '场景乙')+f' | 第{index+1}镜实际机位净板'
            text = text.replace(old, new)
        return text

    def test_compact_supplemental_main_without_reverse(self):
        text = self.compact_fixture()
        filename = 'scene_场景乙_main_16x9.png'
        self.color.save(self.group / filename)
        text += f'补充正打核对：\n- 场景乙 | {filename} | 仅中近景，缺少入口与出口相对关系\n'
        self.assertEqual(self.check(text), [])

    def test_compact_missing_or_undeclared_supplemental_main(self):
        text = self.compact_fixture()
        filename = 'scene_场景乙_main_16x9.png'
        row = f'补充正打核对：\n- 场景乙 | {filename} | 缺全景\n'
        self.assertTrue(any('补充正打核对' in error for error in self.check(text + row)))
        self.color.save(self.group / filename)
        self.assertTrue(any('补充正打核对' in error for error in self.check(text)))

    def test_compact_supplemental_main_location_and_duplicates(self):
        text = self.compact_fixture()
        filename = 'scene_场景乙_main_16x9.png'
        self.color.save(self.group / filename)
        row = f'- 场景乙 | {filename} | 缺全景\n'
        for bad in (row.replace('场景乙 |', '场景甲 |'), row.replace('场景乙 |', '场景丙 |'), row + row, row.replace('缺全景', '')):
            with self.subTest(row=bad):
                self.assertTrue(any('补充正打核对' in error for error in self.check(text + '补充正打核对：\n' + bad)))

    def test_compact_reverse_when_needed(self):
        text = self.compact_fixture()
        self.color.save(self.group / 'scene_场景乙_reverse_16x9.png')
        self.assertEqual(self.check(text), [])

    def test_compact_three_detail_sheets_plus_main(self):
        text = self.compact_fixture()
        for number in (2, 3):
            filename = f'scene_多场景局部_details_{number:02}_16x9.png'
            self.color.save(self.group / filename)
            text = text.replace(f'- SB01-{number:02} | scene_多场景局部_details_01_16x9.png', f'- SB01-{number:02} | {filename}')
        filename = 'scene_场景乙_main_16x9.png'
        self.color.save(self.group / filename)
        text += f'补充正打核对：\n- 场景乙 | {filename} | 缺全景\n'
        self.assertEqual(self.check(text), [])

    def test_scene_identity_evidence_required(self):
        bad='\n'.join(line for line in self.text.splitlines() if not line.startswith('场景身份判定：'))
        self.assertTrue(any('场景身份判定' in e for e in self.check(bad)))

    def test_legacy_scene_mapping_requires_explicit_mode(self):
        old='\n'.join(line for line in self.text.splitlines() if not line.startswith('- SB01-'))
        old=old.replace('场景局部对应表：','场景局部对应表：泛用净板对应全部镜头')
        self.assertTrue(any('场景局部对应表' in e for e in self.check(old)))
        self.assertEqual(self.check(old,legacy=True),[])

    def test_direct_reuse_requires_identical_approved_bytes(self):
        self.assertEqual(self.check(),[])
        asset=self.group/'scene_测试场景_details_16x9.png'
        changed=self.color.copy()
        changed.putpixel((0,0),(100,120,160))
        changed.save(asset)
        self.assertTrue(any('直接复用 bytes differ' in e for e in self.check()))

    def test_reuse_ledger_missing_duplicate_or_unbound_file(self):
        self.assertTrue(any('资产复用核对' in e for e in self.check(add_ledger=False)))
        text=self.text.replace('资产清单：',self.reuse_ledger()+'资产清单：')
        line=next(l for l in text.splitlines() if l.startswith('- scene_测试场景_main'))
        for bad in (text.replace(line+'\n',''),text.replace(line,line+'\n'+line),text.replace(line,line.replace('scene_测试场景_main_16x9.png','scene_未交付_main_16x9.png',1))):
            self.assertTrue(any('资产复用核对' in e for e in self.check(bad)))

    def test_reuse_ledger_requires_approved_origin_and_reason(self):
        ledger=self.reuse_ledger()
        first=ledger.splitlines()[1]
        parts=first.split(' | ')
        bad_source=' | '.join([parts[0],parts[1],'无',parts[3]])
        bad_reason=' | '.join(parts[:3]+['统一格式'])
        for replacement in (bad_source,bad_reason):
            text=self.text.replace('资产清单：',ledger.replace(first,replacement)+'资产清单：')
            self.assertTrue(any('资产复用核对' in e for e in self.check(text)))

    def test_reuse_ledger_local_source_must_exist(self):
        ledger=self.reuse_ledger().replace(str(self.approved),str(Path(self.tmp.name)/'missing-approved'))
        text=self.text.replace('资产清单：',ledger+'资产清单：')
        self.assertTrue(any('approved local source is missing' in e for e in self.check(text)))

    def test_targeted_processing_and_cloud_source_are_allowed(self):
        ledger=self.reuse_ledger()
        ledger=ledger.replace(' | 直接复用 | ', ' | 局部补缺/修复 | ')
        text=self.text.replace('资产清单：',ledger+'资产清单：')
        self.assertEqual(self.check(text),[])
        ledger=self.reuse_ledger()
        for asset in self.approved.glob('*.png'):
            ledger=ledger.replace(str(asset),'https://drive.google.com/file/d/test-approved-fixture/view')
        self.assertEqual(self.check(self.text.replace('资产清单：',ledger+'资产清单：')),[])

    def test_new_pair_below_nine_rejected(self):
        text=self.protagonist_fixture(['甲','乙'],[['甲','乙']],old_pairs=False)
        self.assertTrue(any('new protagonist merging' in e for e in self.check(text)))

    def test_new_pair_only_until_nine(self):
        text=self.protagonist_fixture(['甲','乙'],[['甲','乙']],old_pairs=False)
        for index in range(4):
            self.color.save(self.group/f'extra_{index}.png')
        self.assertEqual(self.check(text),[])
        (self.group/'extra_0.png').unlink()
        self.assertTrue(any('new protagonist merging' in e for e in self.check(text)))

    def test_retained_old_pair_layout_normalization(self):
        text=self.protagonist_fixture(['甲','乙'],[['甲','乙']])
        ledger=self.reuse_ledger()
        filename=next(self.group.glob('*main_characters*')).name
        lines=[]
        for line in ledger.splitlines():
            if line.startswith('- '+filename+' |'):
                line=line.replace(' | 直接复用 |',' | 必要规范排版 |')+'；保留既有双主角合图，仅调整标签'
            lines.append(line)
        text=text.replace('资产清单：','\n'.join(lines)+'\n资产清单：')
        self.assertEqual(self.check(text),[])

    def test_temporary_protagonist_only_needs_actual_view(self):
        filename='protagonist_巡逻者_16x9.png'
        self.color.save(self.group/filename)
        text=self.text.replace('人物判定：纯场景，无角色型实体','人物判定：无篇章主角，巡逻者出镜最多，下一组接背向离开').replace('人物资产表：无',f'人物资产表：\n- 巡逻者 | 镜头主角 | {filename} | 背面全身 | 常态')
        self.assertEqual(self.check(text),[])
        self.assertTrue(any('front/side/back' in e for e in self.check(text.replace('| 镜头主角 |','| 篇章主角 |'))))

    def test_supporting_only_still_requires_one_shot_protagonist(self):
        filename='other_characters_01_巡逻者_16x9.png'
        self.color.save(self.group/filename)
        text=self.text.replace('人物资产表：无',f'人物资产表：\n- 巡逻者 | 配角 | {filename} | 正面全身 | 常态')
        self.assertTrue(any('temporary 镜头主角' in e for e in self.check(text)))

    def test_supporting_sheet_limit_and_no_role_mixing(self):
        text=self.protagonist_fixture(['主角甲'],[['主角甲']])
        filename='other_characters_01_配角阵列_16x9.png'
        self.color.save(self.group/filename)
        for count in (4,5):
            rows='\n'.join(f'- 配角{i} | 配角 | {filename} | 正面全身 | 常态' for i in range(count))
            changed=text.replace('人物资产表：','人物资产表：\n'+rows)
            if count==4:self.assertEqual(self.check(changed),[])
            else:self.assertTrue(any('one to four' in e for e in self.check(changed)))

    def test_visible_identity_cannot_be_missing_from_table(self):
        bad=self.text.replace('唯一角色数量锁定：无','唯一角色数量锁定：巡逻者×1',1)
        self.assertTrue(any('lacks visible identity' in e for e in self.check(bad)))

    def test_low_saturation_scene_warns_without_failing(self):
        arr=np.asarray(self.color.convert('L'))
        low=Image.fromarray(np.stack((arr,arr,np.minimum(arr.astype(int)+2,255).astype('uint8')),axis=2))
        low.save(self.group/'scene_测试场景_main_16x9.png')
        (self.approved/'scene_测试场景_main_16x9.png').write_bytes((self.group/'scene_测试场景_main_16x9.png').read_bytes())
        self.assertEqual(self.check(),[])
        errors,warnings=v.validate(self.root)
        self.assertFalse(errors)
        self.assertTrue(any('statistics alone' in warning for warning in warnings))
        self.assertFalse(any('storyboard' in warning and 'desaturated' in warning for warning in warnings))

    def test_storyboard_remains_monochrome(self):
        self.assertEqual(self.check(),[])
        warnings=v.validate(self.root)[1]
        self.assertFalse(any('storyboard' in warning and 'color-script' in warning for warning in warnings))

    def test_image_review_records_actual_dimensions(self):
        self.assertEqual(self.check(),[])
        content=self.txt.read_text()
        self.assertTrue(any('dimensions differ' in error for error in self.check(content.replace('160x90','3840x2160',1))))
        self.assertTrue(any('图像验收记录' in error for error in self.check(add_review=False)))

    def test_image_review_missing_duplicate_and_vague_result(self):
        self.assertEqual(self.check(),[])
        text=self.txt.read_text()
        line=next(line for line in text.splitlines() if line.startswith('- storyboard_') and ' | 160x90 | ' in line)
        for bad in (text.replace(line+'\n',''),text.replace(line,line+'\n'+line),text.replace(line,line.split(' | ')[0]+' | 160x90 | 已核对')):
            self.assertTrue(any('图像验收记录' in error for error in self.check(bad)))

    def test_budget_requires_actual_counts(self):
        self.assertEqual(self.check(),[])
        text=self.txt.read_text()
        self.assertTrue(any('final count' in error for error in self.check(text.replace('最终=4','最终=9'))))
        self.assertTrue(any('cannot increase' in error for error in self.check(text.replace('初始=4','初始=3'))))
        self.assertTrue(any('图片预算核对' in error for error in self.check(add_budget=False)))

    def test_single_scene_details_accept_numbered_pages(self):
        self.color.save(self.group/'scene_测试场景_details_02_16x9.png')
        self.assertTrue(any('numbered details pages' in error for error in self.check()))

    def test_silent_nine_and_heavy_six_remain_distinct(self):
        self.storyboards([9])
        self.assertEqual(self.check(self.build_text(9,'silent')),[])
        self.storyboards([7])
        self.assertTrue(any('requires 6 panels' in error for error in self.check(self.build_text(7,'heavy'))))

    def test_project_identity_words_do_not_force_runtime_error(self):
        text=self.text.replace('空间合理性核对：无人物','空间合理性核对：历史记录ADAPT-17与其他ADAPT分属不同阶段，按项目证据人工检查')
        self.assertEqual(self.check(text),[])

    def test_new_schema_rejects_reintroduced_duplicate_character_fields(self):
        for field in ('主角清单','主角资产映射','主角判定','人物资产核对','人物资产分表','其他人物合集'):
            self.assertTrue(any('duplicate legacy character field' in error for error in self.check(self.text+field+'：无\n')))
        # Older names must never leak into the copy-ready SD2 prompt either.
        for field in ('主角清单','主角资产映射','人物资产分表'):
            self.assertTrue(any('archival field' in error for error in self.check(sd2_text=self.build_sd2()+field+'：无\n')))

    def test_legacy_cross_shot_dialogue_fragments_require_manual_count(self):
        text=self.text.replace('对白编号：无\n对白衔接：无\n对白：无', '对白编号：D001\n对白衔接：D001=续说\n对白：凯尔：“Keep moving.”',2)
        text='\n'.join(line for line in text.splitlines() if not line.startswith(('对白编号：','对白衔接：')))
        self.assertEqual(self.check(text,legacy=True),[])
        self.assertTrue(any('legacy dialogue without source IDs' in warning for warning in v.validate(self.root,allow_legacy=True)[1]))
        self.assertTrue(self.check(text))

    def test_scene_mode_required_and_unambiguous_in_strict_schema(self):
        for bad in (self.text.replace('场景资产模式：常规\n',''),self.text.replace('场景资产模式：常规','场景资产模式：'),self.text.replace('场景资产模式：常规','场景资产模式：未知'),self.text+'场景资产模式：多场景局部\n'):
            self.assertTrue(any('场景资产模式' in error for error in self.check(bad)))

    def test_legacy_missing_scene_mode_allowed_but_unknown_not_allowed(self):
        self.assertEqual(self.check(self.text.replace('场景资产模式：常规\n',''),legacy=True),[])
        self.assertTrue(any('场景资产模式' in error for error in self.check(self.text.replace('场景资产模式：常规','场景资产模式：未知'),legacy=True)))

    def test_legacy_prose_mapping_does_not_bypass_mode_validation(self):
        text='\n'.join(line for line in self.text.splitlines() if not line.startswith('- SB01-'))
        text=text.replace('场景局部对应表：','场景局部对应表：历史文字映射')
        self.assertEqual(self.check(text,legacy=True),[])
        self.assertEqual(self.check(text.replace('场景资产模式：常规\n',''),legacy=True),[])
        for value in ('未知',''):
            self.assertTrue(any('场景资产模式' in error for error in self.check(text.replace('场景资产模式：常规','场景资产模式：'+value),legacy=True)))

    def test_storyboard_instructions_stay_in_archive_not_sd2(self):
        phrase='故事板不得添加彩色、灰洗或任何色块'
        self.assertEqual(self.check(self.text+'制作备注：'+phrase+'\n'),[])
        self.assertTrue(any('workflow-only storyboard' in error for error in self.check(sd2_text=self.build_sd2()+'制作备注：'+phrase+'\n')))

    def budget_line(self, counts):
        stages=('初始','道具后','配角后','主角后','场景后','故事板后','最终')
        return '图片预算核对：'+'；'.join(f'{name}={count}' for name,count in zip(stages,counts))+'；说明=按顺序处理或记录清晰度跳过原因\n'

    def test_staged_budget_order_and_stop(self):
        images=[Path(f'{i}.png') for i in range(9)]
        self.assertEqual(v.image_budget_errors(self.budget_line([12,11,10,10,9,9,9]),images,legacy=False),[])
        for counts in ([12,11,9,9,8,8,8],[10,11,11,11,9,9,9]):
            self.assertTrue(v.image_budget_errors(self.budget_line(counts),images,legacy=False))

    def mixed_fixture(self, categories=('篇章主角','配角')):
        filename='mixed_characters_佐伊与阿黛_16x9.png'
        self.color.save(self.group/filename)
        rows='\n'.join(f'- {name} | {category} | {filename} | 正侧背全身＋面部特写 | 批准常态' for name,category in zip(('佐伊','阿黛'),categories))
        return self.text.replace('人物判定：纯场景，无角色型实体','人物判定：按批准篇章名单，预算超限合图').replace('人物资产表：无','人物资产表：\n'+rows)

    def test_mixed_character_budget_and_roles(self):
        text=self.mixed_fixture()
        self.assertTrue(any('new protagonist merging' in error for error in self.check(text)))
        for i in range(4):self.color.save(self.group/f'extra_{i}.png')
        self.assertEqual(self.check(text),[])
        for roles in (('篇章主角','篇章主角'),('配角','配角')):
            self.assertTrue(any('mixed_characters' in error for error in self.check(self.mixed_fixture(roles))))

    def test_single_storyboard_keeps_all_shot_records(self):
        self.storyboards([9])
        self.assertEqual(self.check(self.build_text(9,'silent')), [])
        self.storyboards([12])
        text=self.build_text(12,'silent')+'\n内容类型：纯打斗\n打斗节奏依据：连续攻防。\n'
        self.assertEqual(self.check(text), [])
        self.mono.save(self.group/'storyboard_extra_4panel_bw_16x9.png')
        self.assertTrue(any('exactly one storyboard' in error for error in self.check(text)))

    def test_numbered_standard_details_bind_each_shot(self):
        old='scene_测试场景_details_16x9.png'
        (self.group/old).unlink()
        names=['scene_测试场景_details_01_16x9.png','scene_测试场景_details_02_16x9.png']
        for name in names:self.color.save(self.group/name)
        text=self.text
        for i in range(8):
            text=text.replace(f'- SB01-{i+1:02} | {old}',f'- SB01-{i+1:02} | {names[i//4]}')
        self.assertEqual(self.check(text),[])

    def composite_fixture(self):
        filename='scene_场景合辑_01_16x9.png'
        for kind in ('main','reverse'):
            (self.group/f'scene_测试场景_{kind}_16x9.png').unlink()
        self.color.save(self.group/filename)
        text=self.text.replace('scene_测试场景_main_16x9.png',filename)
        rows=['- 测试场景 | main | '+filename+' | 正打01','- 测试场景 | reverse | '+filename+' | 反打01']
        return text+'\n场景拼接对应表：\n'+'\n'.join(rows)+'\n'+self.budget_line([10,10,10,10,3,3,3])

    def test_scene_merging_below_nine_rejected(self):
        text=self.composite_fixture()
        text=text[:text.index('图片预算核对：')]+self.budget_line([3,3,3,3,3,3,3])
        self.assertTrue(any('new scene composites' in error for error in self.check(text)))

    def test_scene_main_reverse_composite_separate_from_details(self):
        text=self.composite_fixture()
        self.assertEqual(self.check(text),[])
        self.assertTrue(self.check(text.replace(' | main | ',' | details | ')))
        self.assertTrue(self.check(text.replace('场景拼接对应表：','无效表：')))

    def test_scene_main_details_mixed_rejected(self):
        text=self.composite_fixture()
        text=text.replace('scene_测试场景_details_16x9.png','scene_场景合辑_01_16x9.png')
        rows=''.join(f'- 测试场景 | details | scene_场景合辑_01_16x9.png | 局部{i+1:02}\n' for i in range(8))
        text=text.replace('图片预算核对：',rows+'图片预算核对：')
        self.assertTrue(any('must not mix' in error for error in self.check(text)))

    def test_standard_details_only_allowed(self):
        text=re.sub(r'补充正打核对：\n- 测试场景[^\n]*\n', '', self.text)
        for kind in ('main','reverse'):
            (self.group/f'scene_测试场景_{kind}_16x9.png').unlink()
        self.assertEqual(self.check(text), [])

    def test_compact_reverse_must_match_location(self):
        text=self.compact_fixture()
        self.color.save(self.group/'scene_不存在地点_reverse_16x9.png')
        self.assertTrue(any('location is absent' in e for e in self.check(text)))

    def test_legacy_budget_preserves_historical_storyboard_reduction(self):
        text=self.budget_line([10,10,10,10,10,9,9])
        images=[Path(f'{i}.png') for i in range(9)]
        self.assertEqual(v.image_budget_errors(text,images,legacy=True), [])
        self.assertTrue(v.image_budget_errors(text,images,legacy=False))

    def test_current_budget_has_no_storyboard_stage(self):
        text=self.budget_line([4,4,4,4,4,4,4]).replace('；故事板后=4','')
        self.assertEqual(v.image_budget_errors(text, list(self.group.glob('*.png')),legacy=False),[])
        text=self.budget_line([10,10,10,10,10,4,4])
        self.assertTrue(any('no storyboard-stage reduction' in e for e in v.image_budget_errors(text,list(self.group.glob('*.png')),legacy=False)))

    def test_transparent_final_image_rejected(self):
        filename=self.group/'storyboard_8panel_bw_16x9.png'
        image=self.mono.convert('RGBA')
        image.putpixel((0,0),(0,0,0,0))
        image.save(filename)
        self.assertTrue(any('opaque' in error for error in self.check()))
        image.putalpha(255)
        image.save(filename)
        self.assertEqual(self.check(), [])
        indexed=self.mono.convert('P')
        indexed.save(filename,transparency=0)
        self.assertTrue(any('opaque' in error for error in self.check()))

    def test_pure_fight_silent_nine_to_twelve(self):
        for count in range(9,13):
            with self.subTest(count=count):
                self.storyboards([4,4,count-8])
                text=self.build_text(count,'silent')+'\n内容类型：纯打斗\n打斗节奏依据：本段连续攻防，按接触反应与准备节拍选择，不凑格。\n'
                self.assertEqual(self.check(text),[])

    def test_pure_fight_bounds_and_other_silent_unchanged(self):
        for count in (8,13):
            self.storyboards([4,4,count-8] if count>8 else [4,4])
            text=self.build_text(count,'silent')+'\n内容类型：纯打斗\n打斗节奏依据：蓄力与连续动作节奏。\n'
            self.assertTrue(any('no-dialogue requires 9–12' in error for error in self.check(text)))
        self.storyboards([4,4,3])
        self.assertTrue(any('no-dialogue requires 9–10' in error for error in self.check(self.build_text(11,'silent'))))

    def test_fight_label_does_not_override_dialogue_eight_or_six(self):
        for count,dialogue,valid in ((8,'short',True),(6,'heavy',True),(12,'short',False),(12,'heavy',False)):
            self.storyboards([4,4,4] if count==12 else [count])
            errors=self.check(self.build_text(count,dialogue)+'\n内容类型：纯打斗\n打斗节奏依据：含对白，仍走对白分组。\n')
            if valid:self.assertEqual(errors,[])
            else:self.assertTrue(any('requires 8 panels' in e or 'requires 6 panels' in e for e in errors))

    def test_pure_fight_requires_rhythm_basis(self):
        self.storyboards([4,4,4])
        self.assertTrue(any('打斗节奏依据' in e for e in self.check(self.build_text(12,'silent')+'\n内容类型：纯打斗\n')))

    def annotated_storyboard(self):
        im=self.mono.convert('RGB')
        draw=ImageDraw.Draw(im)
        draw.line((10,20,55,20),fill=(30,110,235),width=2)
        draw.polygon(((55,20),(48,16),(48,24)),fill=(30,110,235))
        draw.line((90,60,120,60),fill=(225,40,40),width=2)
        im.save(self.group/'storyboard_8panel_bw_16x9.png')
        return self.text+'\n动作辅助标注：SB01-01 蓝色人物向右；SB01-02 红色敌方向右；同组图例固定。\n'

    def test_motion_mark_precheck_and_final_exclusion(self):
        text=self.annotated_storyboard()
        public=self.build_sd2().replace('分镜编号：SB01-01','公共限制：彩色辅助线、运动箭头和图例不进入成片。\n分镜编号：SB01-01',1)
        self.assertEqual(self.check(text,sd2_text=public),[])
        self.assertTrue(any('sparse annotation color precheck only' in warning for warning in v.validate(self.root)[1]))
        self.assertTrue(any('excluding annotations' in e for e in self.check(text)))
        self.assertTrue(any('not grayscale' in e for e in self.check(sd2_text=public)))
        warnings=v.validate(self.root)[1]
        # The screening warning is not a visual or motion pass.
        self.assertFalse(any('visual pass' in warning for warning in warnings))

    def test_colored_art_cannot_use_annotation_declaration_to_pass(self):
        text=self.annotated_storyboard()
        self.color.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.assertTrue(any('not grayscale' in e for e in self.check(text)))
        pastel=Image.new('RGB',(160,90),(210,220,230))
        self.assertFalse(v.sparse_color_annotations(pastel,declared=True))


if __name__=='__main__': unittest.main()
