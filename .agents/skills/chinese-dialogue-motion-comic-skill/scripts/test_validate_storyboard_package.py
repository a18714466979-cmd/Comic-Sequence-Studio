"""Regression fixtures for strict TXT checks; synthetic images are not deliverables."""
import importlib.util
import re
import tempfile
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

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
            '视频文字约束':'允许中文，采用当前剧批准文案',
            '主角判定':'纯场景，无角色型实体','武器轴线核对':'无',
            '主角清单':'无','主角资产映射':'无',
            '对白保全核对':'无对白' if dialogue=='silent' else 'D001对应01，D002对应02，D003对应03',
            '镜头节奏核对':'不同机位','空间合理性核对':'无人物',
            '群像差异化核对':'无群像','追击节奏核对':'无追击',
            '场景局部对应表':'测试场景净板对应全部分镜','人物资产核对':'无人物',
            '人物资产分表':'无','其他人物合集':'无','资产清单':'故事板与场景',
        }
        if tail: header['尾组说明']='整集在此结束，无下一批，剩余有效镜头按实际交付'
        text=''.join(f'{k}：{value}\n' for k,value in header.items())
        for i in range(count):
            text+=f'分镜：{i+1:02}\n'
            for field in ('时间码','景别','机位/角度','运镜','画面/事件','人物站位','本格新增叙事功能','情绪/表演','环境威胁/视觉副线','机位空间','可见范围','动作起止','声源位置','声音','连续性','视频模型约束'):
                text+=field+'：具体测试说明\n'
            text+='唯一角色数量锁定：无\n'
            speaking = i < (3 if dialogue=='heavy' else 1 if dialogue=='short' else 0)
            text += (f'对白编号：D{i+1:03}\n对白衔接：D{i+1:03}=首说\n对白：角色甲：“快走。”\n' if speaking else '对白编号：无\n对白衔接：无\n对白：无\n')
        return text

    def scene_bindings(self, text, count):
        current = v.read_field_block(text, "场景局部对应表") or ""
        if "|" in current:
            return text
        scenes = [p for p in sorted(self.group.glob("*.png")) if "details" in p.name or "scene_九图合并_" in p.name]
        if not scenes:
            return text
        locations = ("场景甲", "场景乙") if "场景乙对应" in current else ("测试场景",)
        rows = [f"- SB01-{k:02} | {scenes[0].name} | 局部01 | {locations[(k-1)%len(locations)]} | 合成环境fixture" for k in range(1, count+1)]
        return text.replace("场景局部对应表："+current, "场景局部对应表：\n"+"\n".join(rows), 1)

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
        text+='视频文字约束：允许成片中文，按当前剧批准文案呈现。\n'
        text+='辅助标记约束：彩色辅助线、箭头、轨迹及图例不得出现在成片，不是道具或特效。\n'
        for i in range(count):
            speaking = i < (3 if dialogue=='heavy' else 1 if dialogue=='short' else 0)
            text += f'分镜编号：SB01-{i+1:02}\n'
            text += '景别：中景\n机位/角度：平视侧前\n人物数量限制：无\n人物位置：无人物\n'
            text += '动作：环境状态变化\n运镜：固定\n场景/环境：测试场景\n'
            text += ('对白：角色甲：“快走。”\n' if speaking else '对白：无\n')
            text += '声音/音效：环境声\n本镜必要限制：无\n'
        production = self.build_text(count, dialogue) if production is None else production
        production = self.scene_bindings(production, count)
        return self.bind_prompt(production, text)

    def check(self, text=None, legacy=False, sd2_text=None):
        use_text = self.text if text is None else text
        has_bom=use_text.startswith('\ufeff')
        use_text=use_text.removeprefix('\ufeff')
        # Synthetic geometry is a declared fixture only, not visual production proof.
        if '图格布局：' not in use_text:
            layouts=[]
            for path in sorted(self.group.glob('*.png')):
                if 'storyboard' in path.name:
                    match=__import__('re').search(r'(\d+)panel',path.name)
                    count=int(match.group(1)) if match else 1
                    rects='；'.join(f'{(i%4)*40},{(i//4)*27},32,18' for i in range(count))
                elif 'details' in path.name or 'scene_九图合并' in path.name:
                    rects='0,0,160,90'
                else:
                    continue
                layouts.append(f'- {path.name}：{rects}')
            use_text='图格布局：\n'+'\n'.join(layouts)+'\n'+use_text
        if '图像验收记录：' not in use_text:
            review = []
            for path in sorted(self.group.glob('*.png')):
                with Image.open(path) as image:
                    w, h = image.size
                review.append(f'- {path.name} | {w}x{h} | 测试图的高反差轮廓和可见结构已核对')
            use_text = '图像验收记录：\n' + '\n'.join(review) + '\n' + use_text
        if has_bom:
            use_text='\ufeff'+use_text
        m = __import__('re').search(r'^格数：(\d+)', use_text, __import__('re').MULTILINE)
        count = int(m.group(1)) if m else 8
        use_text = self.scene_bindings(use_text, count)
        self.txt.write_text(use_text, encoding='utf-8')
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
        for index,count in enumerate(counts):
            self.mono.save(self.group / f'storyboard_{index}_{count}panel_bw_16x9.png')

    def test_multipage_storyboard_bindings(self):
        self.storyboards([6, 6])
        production = '内容类型：纯打斗\n打斗节奏依据：剧情因果完整\n' + self.build_text(12, 'silent')
        good = self.build_sd2(12, 'silent', production=production)
        self.assertEqual(self.check(production, sd2_text=good), [])
        wrong = good.replace('格号01–06', '格号07–12', 1)
        self.assertTrue(any('playback order' in e for e in self.check(production, sd2_text=wrong)))
        self.assertTrue(any('archival field 图像验收记录' in e for e in self.check(production, sd2_text=good+'图像验收记录：无\n')))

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

    def test_audible_count_excludes_speakers_and_punctuation(self):
        self.assertEqual(v.count_audible_characters([
            '长姓名角色甲：“60岁，planB！ ”', '江眠：“内心。”', '无'
        ]), 10)
        # A continuation contributes its fragment; intentional repetitions count again.
        self.assertEqual(v.count_audible_characters([
            '江眠：“我们走，”', '江眠：“现在。”', '江眠：“现在。”'
        ]), 7)

    def test_80_boundary_preserves_six_and_eight_panel_rules(self):
        for classification, panels in [('heavy', 6), ('short', 8)]:
            with self.subTest(classification=classification):
                self.storyboards([panels])
                text = self.build_text(panels, classification)
                # Heavy fixture has two other two-character utterances.
                length = 76 if classification == 'heavy' else 80
                text = text.replace('快走。', '字' * length, 1)
                self.assertEqual(self.check(text), [])
                text = text.replace('字' * length, '字' * (length + 1), 1)
                self.assertTrue(any('exceeds 80' in e for e in self.check(text)))

    def test_overflow_counts_continued_fragments_and_legacy_is_explicit(self):
        self.storyboards([4])
        text = self.build_text(4, 'short').replace('快走。', '字' * 60, 1)
        text = text.replace('对白编号：无\n对白衔接：无\n对白：无',
                            '对白编号：D001\n对白衔接：D001=续说\n对白：角色甲：“' + '字' * 41 + '”', 1)
        text = text.replace('对白规格：1-2句短对白', '对白规格：超过100字对白')
        text = '总发声字数：101\n' + text
        self.assertTrue(any('exceeds 80' in e for e in self.check(text)))
        self.assertEqual(self.check(text, legacy=True), [])
        self.assertTrue(any('总发声字数' in e for e in self.check(text.replace('总发声字数：101', '总发声字数：100'))))

    def test_four_panels_not_justified_by_low_count_or_false_declaration(self):
        self.storyboards([4])
        text = self.build_text(4, 'short')
        self.assertTrue(any('requires 8 panels' in e for e in self.check('总发声字数：101\n' + text)))
        self.assertTrue(any('legacy-only' in e for e in self.check(text.replace('1-2句短对白', '超过100字对白'))))

    def test_episode_tail_does_not_relax_audible_ceiling(self):
        self.storyboards([6])
        text = self.build_text(6, 'short', tail=True).replace('快走。', '字' * 81, 1)
        self.assertTrue(any('exceeds 80' in e for e in self.check(text)))
        text = text.replace('字' * 81, '字' * 80)
        self.assertEqual(self.check(text), [])
        self.storyboards([5])
        self.assertTrue(any('at least 6' in e for e in self.check(self.build_text(5, 'short', True))))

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
        self.assertEqual(self.check(self.text.replace('视频文字约束：','视频文字约束：HUD界面可以中文；')),[])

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
        text='场景资产模式：多场景局部\n场景清单：场景甲；场景乙\n'+self.text.replace('测试场景净板对应全部分镜','场景甲对应01；场景乙对应02至08')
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

    def test_pure_fight_11_and_12_with_honest_paging(self):
        for count in (11, 12):
            self.storyboards([6, count - 6])
            base = self.build_text(count, 'silent')
            self.assertTrue(any('10-panel maximum' in e for e in self.check(base)))
            fight = '内容类型：纯打斗\n打斗节奏依据：连续动作有独立结果且衔接紧密\n'
            self.assertEqual(self.check(fight + base), [])
            self.assertTrue(any('打斗节奏依据' in e for e in self.check('内容类型：纯打斗\n' + base)))

    def test_image_review_checks_real_dimensions(self):
        assets = sorted(self.group.glob('*.png'))
        good = ''.join(f'- {path.name} | 160x90 | 可辨认有效结构与边缘\n' for path in assets)
        self.assertEqual(self.check('图像验收记录：\n' + good + self.text), [])
        bad = good.replace('160x90', '320x180', 1)
        self.assertTrue(any('dimensions differ' in e for e in self.check('图像验收记录：\n' + bad + self.text)))

    def test_silent_nine_ten_and_tail(self):
        for count in (9, 10):
            self.storyboards([9] if count == 9 else [6, 4])
            self.assertEqual(self.check(self.build_text(count, 'silent')), [])
        for count in (1, 6, 8):
            self.storyboards([count])
            self.assertTrue(any('requires 9–10 panels' in e for e in self.check(self.build_text(count, 'silent'))))
            tail_errors = self.check(self.build_text(count, 'silent', True))
            self.assertEqual(bool(tail_errors), count < 6)
            self.assertEqual(self.check(self.build_text(count, 'silent'), legacy=True), [])
        self.storyboards([11])
        self.assertTrue(any('10-panel maximum' in e for e in self.check(self.build_text(11, 'silent'))))

    def test_continuation_and_quoted_semicolon(self):
        text=self.text.replace('对白编号：无\n对白衔接：无\n对白：无', '对白编号：D001\n对白衔接：D001=续说\n对白：角色甲：“Stay; move.”',1)
        self.assertEqual(self.check(text),[])
        self.assertTrue(self.check(text.replace('D001=续说','D001=首说')))

    def test_nine_images_and_scene_triplet(self):
        for i in range(6): self.color.save(self.group/f'extra{i}.png')
        self.assertTrue(any('nine-image' in e for e in self.check()))
        for f in self.group.glob('extra*'): f.unlink()
        (self.group/'scene_测试场景_reverse_16x9.png').unlink()
        self.assertTrue(any('missing reverse' in e for e in self.check()))

    def test_storyboard_color_and_scene_gray(self):
        self.color.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.assertTrue(any('not grayscale' in e for e in self.check()))
        self.mono.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.mono.save(self.group/'scene_测试场景_main_16x9.png')
        self.assertTrue(any('near-monochrome' in e for e in self.check()))

    def test_sd2_prompt_required_and_separate(self):
        self.assertEqual(self.check(),[])
        self.sd2.unlink()
        errs=v.validate(self.root)[0]
        self.assertTrue(any('SD2_prompt.txt is missing' in e for e in errs))
        bad=self.build_sd2().replace('景别：中景\n','景别：\n',1)
        self.assertTrue(any('requires non-empty 景别' in e for e in self.check(sd2_text=bad)))
        bad=self.build_sd2()+'源镜号：R01\n'
        self.assertTrue(any('archival field 源镜号' in e for e in self.check(sd2_text=bad)))
        for field in ('主角清单','主角资产映射'):
            self.assertTrue(any('archival field '+field in e for e in self.check(sd2_text=self.build_sd2()+field+'：无\n')))

    def test_main_characters_allowed_below_nine(self):
        self.color.save(self.group/'main_characters_角色甲与奥伦_双主角三视图_16x9.png')
        text=self.text.replace('主角清单：无','主角清单：角色甲；奥伦').replace('主角资产映射：无','主角资产映射：\n- main_characters_角色甲与奥伦_双主角三视图_16x9.png：角色甲；奥伦').replace('主角判定：纯场景，无角色型实体','主角判定：篇章主角角色甲与奥伦')
        self.assertEqual(self.check(text),[])

    def protagonist_fixture(self, names, allocations):
        text=self.text.replace('主角清单：无','主角清单：'+'；'.join(names)).replace('主角判定：纯场景，无角色型实体','主角判定：篇章主角'+'、'.join(names))
        lines=[]
        for index,identities in enumerate(allocations):
            kind='protagonist' if len(identities)==1 else 'main_characters'
            filename=f'{index:02}_{kind}_'+ '与'.join(identities)+'_三视图_16x9.png'
            self.color.save(self.group/filename)
            lines.append('- '+filename+'：'+'；'.join(identities))
        return text.replace('主角资产映射：无','主角资产映射：\n'+'\n'.join(lines))

    def test_fixed_protagonist_packing_positive(self):
        names=['角色甲','角色乙','奥伦','佐伊','雷恩']
        for count in range(1,6):
            with self.subTest(count=count):
                for asset in self.group.glob('*三视图*'):asset.unlink()
                allocations=[names[:count][i:i+2] for i in range(0,count,2)]
                self.assertEqual(self.check(self.protagonist_fixture(names[:count],allocations)),[])

    def test_missing_protagonist_identity_rejected(self):
        text=self.protagonist_fixture(['角色甲','角色乙','奥伦','佐伊'],[['角色甲','角色乙']])
        self.assertTrue(any('cover every' in e for e in self.check(text)))

    def test_approved_separate_pair_allowed_within_budget(self):
        text=self.protagonist_fixture(['角色甲','角色乙'],[['角色甲'],['角色乙']])
        self.assertEqual(self.check(text), [])

    def budget(self, count):
        return f'九图优化记录：原始总图数=10；道具：无法再合；配角：无法再合；主角：无配对对象；主配：检查完毕；场景：检查完毕；故事板：检查完毕；最终总图数={count}\n'

    def mixed_fixture(self):
        filename='protagonist_with_support_江眠与江晚_16x9.png'
        self.color.save(self.group/filename)
        text=self.text.replace('主角清单：无','主角清单：江眠').replace('主角判定：纯场景，无角色型实体','主角判定：篇章主角江眠')
        text=text.replace('主角资产映射：无',f'主角资产映射：\n- {filename}：江眠\n混合人物资产映射：\n- {filename}：江眠；江晚')
        return self.budget(5)+text

    def test_mixed_character_sheet_preserves_roles(self):
        text=self.mixed_fixture()
        self.assertEqual(self.check(text), [])
        self.assertTrue(any('preceding stages' in e for e in self.check(text.replace('道具：无法再合；',''))))
        self.assertTrue(any('distinct supporting' in e for e in self.check(text.replace('江眠；江晚','江眠；江眠'))))
        self.assertTrue(any('混合人物资产映射' in e for e in self.check(text.replace('混合人物资产映射：','未登记：'))))

    def test_mixed_character_no_duplicate_support_or_false_final_count(self):
        text=self.mixed_fixture()
        self.color.save(self.group/'other_characters_01_江晚_16x9.png')
        self.assertTrue(any('duplicated in other_characters' in e for e in self.check(text)))
        self.assertTrue(any('does not match' in e for e in self.check(text)))

    def test_similar_supporting_names_are_not_duplicates(self):
        text=self.mixed_fixture().replace('江晚','王明').replace('最终总图数=5','最终总图数=6')
        old=self.group/'protagonist_with_support_江眠与江晚_16x9.png'
        old.rename(self.group/'protagonist_with_support_江眠与王明_16x9.png')
        self.color.save(self.group/'other_characters_01_王明远_16x9.png')
        self.assertEqual(self.check(text), [])

    def packed_scene_fixture(self, source='常规'):
        for path in self.group.glob('scene_*'): path.unlink()
        filename='scene_九图合并_01_16x9.png'
        self.color.save(self.group/filename)
        names='测试场景' if source=='常规' else '场景甲；场景乙'
        views='测试场景/main；测试场景/reverse；测试场景/details' if source=='常规' else '场景甲/details；场景乙/details'
        scene_cells='0,0,64,36；80,0,64,36' + ('；0,45,64,36' if source=='常规' else '')
        board_cells='；'.join(f'{(i%4)*40},{(i//4)*27},32,18' for i in range(8))
        layout=f'图格布局：\n- {filename}：{scene_cells}\n- storyboard_8panel_bw_16x9.png：{board_cells}\n'
        return (layout+self.budget(2)+f'场景资产模式：九图合并\n场景合并来源：{source}\n场景清单：{names}\n'
                f'场景视图映射：\n- {filename}：{views}\n'+self.text)

    def test_packed_scene_preserves_all_source_views(self):
        text=self.packed_scene_fixture()
        self.assertEqual(self.check(text), [])
        self.assertTrue(any('omits required' in e for e in self.check(text.replace('测试场景/reverse；',''))))
        self.assertTrue(any('preceding stages' in e for e in self.check(text.replace('主配：检查完毕；',''))))
        self.assertTrue(any('must bind every scene' in e for e in self.check(text.replace('scene_九图合并_01_16x9.png：','missing.png：'))))
        self.assertTrue(any('one-to-one' in e for e in self.check(text.replace('0,0,64,36；80,0,64,36；0,45,64,36','0,0,160,90'))))
        self.assertEqual(self.check(self.packed_scene_fixture('多场景局部')), [])

    def test_ten_panel_packing_is_last_stage_exception(self):
        self.storyboards([10])
        text=self.build_text(10,'silent')
        self.assertTrue(any('exactly two storyboard' in e for e in self.check(text)))
        text=self.budget(4)+'故事板排版模式：九图合并\n'+text
        self.assertEqual(self.check(text), [])
        self.assertTrue(any('preceding stages' in e for e in self.check(text.replace('场景：检查完毕；',''))))

    def test_sparse_motion_arrows_allowed_full_color_still_rejected(self):
        pixels=np.array(self.mono.convert('RGB'))
        pixels[20:22,20:100]=(255,0,0)
        Image.fromarray(pixels).save(self.group/'storyboard_8panel_bw_16x9.png')
        self.assertTrue(any('declared sparse' in e for e in self.check()))
        text='故事板运动标注：01红线江眠向画面右侧走，02蓝色曲线手机飞向右下方\n'+self.text
        self.assertEqual(self.check(text), [])
        prompt=self.build_sd2().replace('辅助标记约束：彩色辅助线、箭头、轨迹及图例不得出现在成片，不是道具或特效。\n','')
        self.assertTrue(any('final-video exclusion' in e for e in self.check(text,sd2_text=prompt)))
        self.color.save(self.group/'storyboard_8panel_bw_16x9.png')
        self.assertTrue(any('declared sparse' in e for e in self.check(text)))

    def test_individual_cell_geometry_not_just_canvas(self):
        required={'storyboard.png':((160,90),2),'details.png':((160,90),None)}
        good='图格布局：\n- storyboard.png：0,0,64,36；80,0,64,36\n- details.png：0,0,160,90\n'
        self.assertEqual(v.cell_layout_errors(good,required), [])
        for bad, message in ((good.replace('64,36','36,36'),'not 16:9'),
                             (good.replace('80,0','140,0'),'outside'),
                             (good.replace('80,0','0,0'),'overlap'),
                             (good.replace('；80,0,64,36',''),'declares 2'),
                             (good.replace('- details.png：0,0,160,90\n',''),'cover every')):
            with self.subTest(message=message):
                self.assertTrue(any(message in e for e in v.cell_layout_errors(bad,required)))

    def test_three_on_one_sheet_rejected(self):
        text=self.protagonist_fixture(['角色甲','角色乙','奥伦'],[['角色甲','角色乙','奥伦']])
        self.assertTrue(any('exactly two' in e for e in self.check(text)))

    def test_protagonist_binding_duplicate_extra_and_missing_file(self):
        text=self.protagonist_fixture(['角色甲','角色乙'],[['角色甲','角色乙']])
        file=next(self.group.glob('*main_characters*'))
        for bad in (text.replace(file.name+'：角色甲；角色乙',file.name+'：角色甲；角色甲'),text.replace(file.name+'：角色甲；角色乙',file.name+'：角色甲；奥伦'),text.replace(file.name,'missing_main_characters_角色甲角色乙.png')):
            with self.subTest(bad=bad):self.assertTrue(self.check(bad))

    def test_protagonist_mapping_required_strict_legacy_optional(self):
        old='\n'.join(line for line in self.text.splitlines() if not line.startswith(('主角清单：','主角资产映射：')))
        self.assertTrue(any('主角清单' in e for e in self.check(old)))
        self.assertEqual(self.check(old,legacy=True),[])

    def test_no_entity_cannot_hide_protagonist_asset(self):
        self.color.save(self.group/'protagonist_角色甲_三视图_16x9.png')
        self.assertTrue(any('no protagonist assets' in e for e in self.check()))

    def test_sd2_dialogue_drop_change_and_speaker_rejected(self):
        for replacement in ('无','角色甲：“停下。”','角色乙：“快走。”'):
            with self.subTest(replacement=replacement):
                prompt=self.build_sd2().replace('角色甲：“快走。”',replacement)
                self.assertTrue(any('dialogue/speaker differs' in e for e in self.check(sd2_text=prompt)))

    def test_sd2_unique_and_ordered_shot_ids(self):
        prompt=self.build_sd2()
        for bad in (prompt.replace('SB01-02','SB01-01'),prompt.replace('SB01-02','SB01-99'),prompt.replace('SB01-01','SWAP').replace('SB01-02','SB01-01').replace('SWAP','SB01-02')):
            with self.subTest(bad=bad):self.assertTrue(any('shot IDs' in e for e in self.check(sd2_text=bad)))

    def test_sd2_quantity_mismatch_rejected(self):
        prompt=self.build_sd2().replace('人物数量限制：无','人物数量限制：角色甲×2',1)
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
        prompt=self.build_sd2().replace('按彩色资产上色，禁止黑白、灰度或线稿成片帧。','使用黑白和彩色画面。').replace('允许成片中文，按当前剧批准文案呈现。','禁止中文，仅允许英文。')
        errs=self.check(sd2_text=prompt)
        self.assertTrue(any('forbid black-and-white' in e for e in errs))
        self.assertTrue(any('allow Chinese' in e for e in errs))

    def test_sd2_equivalent_restriction_wording(self):
        prompt=self.build_sd2().replace('禁止黑白','不出现黑白').replace('允许成片中文','字幕和界面可以使用中文').replace('本镜必要限制：','连续性限制：')
        self.assertEqual(self.check(sd2_text=prompt),[])

    def test_chinese_dialogue_and_hud_copy_are_allowed(self):
        text=self.text.replace('快走。','打开中文界面，检查状态。')
        prompt=self.build_sd2().replace('快走。','打开中文界面，检查状态。')
        self.assertEqual(self.check(text,sd2_text=prompt),[])

    def test_english_only_video_gate_is_rejected(self):
        text=self.text.replace('允许中文，采用当前剧批准文案','禁止中文，仅允许英文')
        self.assertTrue(any('allow Chinese' in e for e in self.check(text)))

    def test_approved_foreign_dialogue_can_be_preserved(self):
        text=self.text.replace('快走。','Move.')
        prompt=self.build_sd2().replace('快走。','Move.')
        self.assertEqual(self.check(text,sd2_text=prompt),[])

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

if __name__=='__main__': unittest.main()
