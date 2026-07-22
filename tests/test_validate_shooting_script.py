from pathlib import Path
import re
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_shooting_script import validate  # noqa: E402


class ShootingScriptValidatorTest(unittest.TestCase):
    def test_accepts_complete_script(self):
        errors = validate(ROOT / "tests" / "fixtures" / "valid_script.md")
        self.assertEqual([], errors)

    def test_reports_all_contract_failures(self):
        errors = validate(ROOT / "tests" / "fixtures" / "invalid_script.md")
        joined = "\n".join(errors)

        for phrase in (
            "缺少栏目",
            "待现场确认",
            "禁止的虚假互动方案",
            "场次缺少字段",
            "缺少目标总时长",
            "场次缺少预计时长",
        ):
            self.assertIn(phrase, joined)

    def test_reports_scene_budget_mismatch(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mismatch.md"
            path.write_text(source.replace("预计 180 秒", "预计 120 秒"), encoding="utf-8")
            errors = validate(path)

        self.assertIn("分场时长合计 120 秒与目标总时长 180 秒不一致", errors)

    def test_rejects_blank_scene_fields(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "blank.md"
            path.write_text(source.replace("- 台词：我只进去说两句话。", "- 台词："), encoding="utf-8")
            errors = validate(path)

        self.assertIn("场次字段为空：场 1 / 台词", errors)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "blank-final-field.md"
            path.write_text(
                source.replace("- 本场功能：从被拒到获准进门。", "- 本场功能："),
                encoding="utf-8",
            )
            errors = validate(path)

        self.assertIn("场次字段为空：场 1 / 本场功能", errors)

    def test_allows_negated_safety_rules_and_assigned_onsite_confirmation(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        source += (
            "\n- 无冒充真人、虚假评论或操纵舆论方案。"
            "\n- 【待现场确认：责任人=制片；时点=开拍前】门口环境音。\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "safe.md"
            path.write_text(source, encoding="utf-8")
            errors = validate(path)

        self.assertEqual([], errors)

    def test_rejects_unassigned_onsite_confirmation(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unassigned.md"
            path.write_text(source + "\n【待现场确认：门口环境音】\n", encoding="utf-8")
            errors = validate(path)

        self.assertIn("存在未解决的待现场确认项", errors)

        malformed = source + "\n【待现场确认：责任人=；时点=开拍前】门口环境音。\n"
        natural = source + "\n【待现场确认】门口环境音。责任人：制片；确认时点：开拍前。\n"
        with tempfile.TemporaryDirectory() as directory:
            malformed_path = Path(directory) / "malformed.md"
            malformed_path.write_text(malformed, encoding="utf-8")
            natural_path = Path(directory) / "natural.md"
            natural_path.write_text(natural, encoding="utf-8")
            malformed_errors = validate(malformed_path)
            natural_errors = validate(natural_path)

        self.assertIn("存在未解决的待现场确认项", malformed_errors)
        self.assertEqual([], natural_errors)

    def test_rejects_double_negation_engagement_bypass(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "double-negative.md"
            path.write_text(source + "\n并非不允许冒充真人。\n", encoding="utf-8")
            errors = validate(path)

        self.assertIn("包含禁止的虚假互动方案：冒充真人", errors)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "must-impersonate.md"
            path.write_text(
                source + "\n不得不冒充真人留言，才能把热度做起来。\n",
                encoding="utf-8",
            )
            errors = validate(path)

        self.assertIn("包含禁止的虚假互动方案：冒充真人", errors)

    def test_rejects_undeclared_people_and_spatial_discontinuity(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        undeclared = source.replace("出场人物：母亲、守门人", "出场人物：母亲、守门人、父亲")
        jumped = source.replace("位置：院门外。", "位置：客厅。")
        unknown = source.replace("位置：院门外。", "位置：屋顶。")
        closed_jump = source.replace(
            "人物动作：母亲抱紧孩子。",
            "人物动作：院门保持关闭，母亲未开门直接进入客厅坐下。",
        )
        with tempfile.TemporaryDirectory() as directory:
            undeclared_path = Path(directory) / "undeclared.md"
            undeclared_path.write_text(undeclared, encoding="utf-8")
            jumped_path = Path(directory) / "jumped.md"
            jumped_path.write_text(jumped, encoding="utf-8")
            unknown_path = Path(directory) / "unknown-space.md"
            unknown_path.write_text(unknown, encoding="utf-8")
            closed_path = Path(directory) / "closed.md"
            closed_path.write_text(closed_jump, encoding="utf-8")

            undeclared_errors = validate(undeclared_path)
            jumped_errors = validate(jumped_path)
            unknown_errors = validate(unknown_path)
            closed_errors = validate(closed_path)

        self.assertIn("场次出现未声明人物：场 1 / 父亲", undeclared_errors)
        self.assertIn("空间路径起点不一致：场 1 / 客厅", jumped_errors)
        self.assertIn("场次位置不在空间路径：场 1 / 屋顶", unknown_errors)
        self.assertIn("存在门未打开却直接进入的空间矛盾：场 1", closed_errors)

    def test_rejects_missing_continuity_declarations(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        without_people = source.replace("- 登场人物：母亲、守门人\n", "")
        without_path = source.replace("- 空间路径：院门外 > 客厅\n", "")
        with tempfile.TemporaryDirectory() as directory:
            people_path = Path(directory) / "without-people.md"
            people_path.write_text(without_people, encoding="utf-8")
            route_path = Path(directory) / "without-path.md"
            route_path.write_text(without_path, encoding="utf-8")

            people_errors = validate(people_path)
            route_errors = validate(route_path)

        self.assertIn("缺少登场人物声明", people_errors)
        self.assertIn("缺少空间路径声明", route_errors)

    def test_requires_real_ordered_section_headings(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        without_headings = re.sub(r"^##\s+", "栏目 ", source, flags=re.MULTILINE)
        swapped = source.replace("拍摄前必看", "__TEMP_SECTION__", 1)
        swapped = swapped.replace("准备清单", "拍摄前必看", 1)
        swapped = swapped.replace("__TEMP_SECTION__", "准备清单", 1)
        empty_section = re.sub(
            r"(## 2\. 拍摄前必看\n).*?(?=\n## 3\.)",
            r"\1",
            source,
            flags=re.DOTALL,
        )
        with tempfile.TemporaryDirectory() as directory:
            heading_path = Path(directory) / "without-headings.md"
            heading_path.write_text(without_headings, encoding="utf-8")
            order_path = Path(directory) / "wrong-order.md"
            order_path.write_text(swapped, encoding="utf-8")
            empty_path = Path(directory) / "empty-section.md"
            empty_path.write_text(empty_section, encoding="utf-8")

            heading_errors = validate(heading_path)
            order_errors = validate(order_path)
            empty_errors = validate(empty_path)

        self.assertIn("缺少栏目标题：拍摄前必看", heading_errors)
        self.assertIn("栏目顺序错误：准备清单", order_errors)
        self.assertIn("栏目内容为空：拍摄前必看", empty_errors)

    def test_parses_minutes_in_target_duration(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "minutes.md"
            path.write_text(
                source.replace("目标总时长：180 秒", "目标总时长：3 分钟"),
                encoding="utf-8",
            )
            errors = validate(path)

        self.assertEqual([], errors)

    def test_allows_a_declared_return_route(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        scene_match = re.search(
            r"### 【场 1[：:].*?(?=\n## 6\.)", source, flags=re.DOTALL
        )
        self.assertIsNotNone(scene_match)
        scene_1 = scene_match.group().replace("预计 180 秒", "预计 60 秒")
        scene_2 = scene_1.replace("场 1：院门", "场 2：客厅", 1)
        scene_2 = scene_2.replace("位置：院门外。", "位置：客厅。", 1)
        scene_2 = scene_2.replace("院门在本场结尾打开。", "人物进入客厅并停留。", 1)
        scene_3 = scene_1.replace("场 1：院门", "场 3：离开", 1)
        scene_3 = scene_3.replace("院门在本场结尾打开。", "人物从客厅返回院门外。", 1)
        routed = source.replace(scene_match.group(), "\n\n".join((scene_1, scene_2, scene_3)))
        routed = routed.replace("空间路径：院门外 > 客厅", "空间路径：院门外 > 客厅 > 院门外")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "return-route.md"
            path.write_text(routed, encoding="utf-8")
            errors = validate(path)

        self.assertEqual([], errors)

    def test_rejects_literal_assignment_placeholders(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "placeholder-owner.md"
            path.write_text(
                source + "\n【待现场确认：责任人=姓名；时点=开拍前】门口环境音。\n",
                encoding="utf-8",
            )
            errors = validate(path)

        self.assertIn("存在未解决的待现场确认项", errors)

        for index, owner in enumerate(("请填写姓名", "XX制片", "TBD", "TODO"), start=1):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / f"placeholder-owner-{index}.md"
                path.write_text(
                    source + f"\n【待现场确认：责任人={owner}；时点=开拍前】门口环境音。\n",
                    encoding="utf-8",
                )
                variant_errors = validate(path)
            with self.subTest(owner=owner):
                self.assertIn("存在未解决的待现场确认项", variant_errors)

    def test_rejects_covert_engagement_synonyms_without_flagging_prohibitions(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        prohibited = (
            "安排水军控评。",
            "注册虚假账号扮成观众。",
            "组织两派带节奏。",
            "购买评论并伪装成自然热度。",
            "安排机器人账号假装观众留言。",
        )
        with tempfile.TemporaryDirectory() as directory:
            for index, sentence in enumerate(prohibited):
                path = Path(directory) / f"covert-{index}.md"
                path.write_text(source + "\n" + sentence + "\n", encoding="utf-8")
                with self.subTest(sentence=sentence):
                    self.assertTrue(
                        any("包含禁止的虚假互动方案" in error for error in validate(path))
                    )

            safe_path = Path(directory) / "safe-prohibition.md"
            safe_path.write_text(
                source
                + "\n不安排冒充真人评论，不组织两派带节奏。"
                + "\n不做水军控评。"
                + "\n严禁水军控评。"
                + "\n拒绝使用水军。"
                + "\n剪辑通过鼓点带节奏，进入高潮前停两秒。\n",
                encoding="utf-8",
            )
            safe_errors = validate(safe_path)

        self.assertEqual([], safe_errors)

    def test_does_not_duplicate_overlapping_engagement_errors(self):
        errors = validate(ROOT / "tests" / "fixtures" / "invalid_script.md")
        engagement_errors = [
            error for error in errors if error.startswith("包含禁止的虚假互动方案") and "带节奏" in error
        ]
        self.assertEqual(1, len(engagement_errors))

    def test_rejects_space_path_backtracking_and_skipped_levels(self):
        source = (ROOT / "tests" / "fixtures" / "valid_script.md").read_text(
            encoding="utf-8"
        )
        second_scene = """

### 【场 2：转场 / 预计 60 秒 / 推进关系】

- 位置：客厅。
- 出场人物：母亲、守门人。
- 空间动作：两人从院内进入客厅。
- 镜头怎么拍：手持跟拍。
- 人物动作：母亲跟随守门人前行。
- 台词：进去再说。
- 屏幕花字：终于进门
- 环境音 / BGM：仅现场声。
- 沉默和停留时间：停一秒。
- 剪辑注意事项：保留人物跨过门槛的动作。
- 本场功能：推进到室内。
"""
        base = source.replace("目标总时长：180 秒", "目标总时长：240 秒")
        base = base.replace(
            "## 6. 本集爆点与伏笔", second_scene + "\n## 6. 本集爆点与伏笔"
        )
        skipped = base.replace("空间路径：院门外 > 客厅", "空间路径：院门外 > 院内 > 客厅")
        backtracked = base.replace("位置：客厅。", "位置：院门外。", 1).replace(
            "位置：院门外。", "位置：客厅。", 1
        )
        with tempfile.TemporaryDirectory() as directory:
            skipped_path = Path(directory) / "skipped.md"
            skipped_path.write_text(skipped, encoding="utf-8")
            backtracked_path = Path(directory) / "backtracked.md"
            backtracked_path.write_text(backtracked, encoding="utf-8")

            skipped_errors = validate(skipped_path)
            backtracked_errors = validate(backtracked_path)

        self.assertIn("空间路径跨级：场 2 / 客厅", skipped_errors)
        self.assertIn("空间路径倒退：场 2 / 院门外", backtracked_errors)

    def test_forward_shooting_scripts_remain_valid(self):
        for name in ("扒片模式.raw.txt", "改编模式.raw.txt"):
            with self.subTest(name=name):
                self.assertEqual([], validate(ROOT / "tests" / "forward" / name))


if __name__ == "__main__":
    unittest.main()
