from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
REFERENCES = ROOT / "references"

REQUIRED_REFERENCES = {
    "工作模式与输入输出.md",
    "最终拍摄稿模板.md",
    "类型与目标受众.md",
    "爆款结构组件库.md",
    "高保真改编规则.md",
    "工具启动条件.md",
    "反例与风险边界.md",
    "结构金标准样例.md",
}


class SkillContractTest(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")

    def test_declares_both_continuous_modes(self):
        for phrase in ("扒片模式", "改编模式", "结构指纹", "母版拍摄稿"):
            self.assertIn(phrase, self.text)

    def test_routes_native_video_before_optional_tools(self):
        for phrase in (
            "原生视频理解优先",
            "默认不调用",
            "用户明确要求",
            "关键事实",
            "局部复核",
        ):
            self.assertIn(phrase, self.text)

    def test_requires_project_persistence_and_validation(self):
        for phrase in (
            "短视频剧本项目",
            "validate_shooting_script.py",
            "交付前",
            "待现场确认",
        ):
            self.assertIn(phrase, self.text)

    def test_both_modes_require_the_full_output_contract(self):
        self.assertIn(
            "扒片和改编都必须读取 [最终拍摄稿模板]",
            self.text,
        )
        template = (ROOT / "assets" / "shooting-script-template.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("默认 9:16，可按原片或用户要求调整", template)
        for section in (
            "剧本标题与本集任务",
            "拍摄前必看",
            "准备清单",
            "人物表演规则",
            "逐场、逐镜头拍摄剧本",
            "本集爆点与伏笔",
            "剪辑与发布建议",
            "拍摄验收表",
        ):
            self.assertIn(section, template)
        for field in (
            "登场人物：",
            "空间路径：",
            "位置：",
            "出场人物：",
            "空间动作：",
            "镜头怎么拍：",
            "人物动作：",
            "台词：",
            "屏幕花字：",
            "环境音 / BGM：",
            "沉默和停留时间：",
            "剪辑注意事项：",
            "本场功能：",
        ):
            self.assertIn(field, template)

    def test_references_exist_and_are_routed(self):
        existing = {path.name for path in REFERENCES.glob("*.md")}
        self.assertEqual(REQUIRED_REFERENCES, existing)
        for filename in REQUIRED_REFERENCES:
            self.assertIn(f"references/{filename}", self.text)

    def test_forbids_retrospective_fabrication_and_covert_engagement(self):
        for phrase in ("不得编造", "不得只换名字", "不生成小号冒充真人"):
            self.assertIn(phrase, self.text)

    def test_forbids_upgrading_promised_evidence_into_a_present_prop(self):
        workflow = (REFERENCES / "工作模式与输入输出.md").read_text(encoding="utf-8")
        risks = (REFERENCES / "反例与风险边界.md").read_text(encoding="utf-8")
        for phrase in ("证据状态不可升级", "提及", "承诺提供", "实物在场", "当场出示", "已经核验"):
            self.assertIn(phrase, workflow)
        self.assertIn("不能把“可以拿病历”写成现场取出病历袋", risks)

    def test_structure_gold_example_matches_the_scene_contract(self):
        example = (REFERENCES / "结构金标准样例.md").read_text(encoding="utf-8")
        for field in ("位置：", "出场人物：", "空间动作：", "本场功能："):
            self.assertIn(field, example)

        protocol = (REFERENCES / "最终拍摄稿模板.md").read_text(encoding="utf-8")
        self.assertIn("## 5. 逐场、逐镜头拍摄剧本", protocol)
        for field in ("位置：", "出场人物：", "空间动作：", "本场功能："):
            self.assertIn(field, protocol)

    def test_does_not_promote_literal_assignment_placeholders(self):
        documents = [self.text, (ROOT / "assets" / "shooting-script-template.md").read_text(encoding="utf-8")]
        documents.extend(path.read_text(encoding="utf-8") for path in REFERENCES.glob("*.md"))
        self.assertNotIn("责任人=姓名", "\n".join(documents))


if __name__ == "__main__":
    unittest.main()
