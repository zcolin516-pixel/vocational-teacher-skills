# 职业教育教师技能包

面向职业院校老师的 **19 个技能**，覆盖备课、课件、试卷与教研写作。

## 固定下载入口

- [Gitee 下载 · 主分支](https://gitee.com/njgzx_colin/vocational-teacher-skills/repository/archive/main.zip)
- [GitHub 下载 · 核心版（6 个技能）](https://github.com/zcolin516-pixel/vocational-teacher-skills/releases/latest/download/vocational-teacher-skills-core.zip)
- [GitHub 下载 · 完整版（19 个技能）](https://github.com/zcolin516-pixel/vocational-teacher-skills/releases/latest/download/vocational-teacher-skills-team.zip)
- [GitHub 下载 · 教案单技能（vocational-lesson-plan.zip）](https://github.com/zcolin516-pixel/vocational-teacher-skills/releases/latest/download/vocational-lesson-plan.zip)

## 怎么使用

解压后，用 WorkBuddy、Claude Code 或 Codex 打开项目目录。上传教材、课件或知识点清单，再按要做的事选技能。第一次使用请看 [老师上手指南](docs/同事上手.md)。

> 请用高职课堂教案技能，参考教材和配套课件，制作一份 2 课时的 Word 教案。

教案默认快速生成。需要精修时可以接着说“请精修这份 Word，核对分页，保留原件，另存一份”。两种模式均只交付 Word。

## 按教学场景找技能

### 备课与资料整理

| 要做的事 | 技能 |
| --- | --- |
| 高职 Word 教案 | [vocational-lesson-plan](skills/vocational-lesson-plan/SKILL.md) |
| 扫描资料 OCR 与图块定位 | [glmocr](skills/glmocr/SKILL.md) |
| 教材 PDF 转 Markdown | [convert-pdf-to-md](skills/convert-pdf-to-md/SKILL.md) |
| 网页资料转 Markdown | [defuddle](skills/defuddle/SKILL.md) |
| 联网检索教学资料 | [agent-reach](skills/agent-reach/SKILL.md) |
| 整理 Obsidian 教学笔记 | [obsidian-markdown](skills/obsidian-markdown/SKILL.md) |

### 课件、课堂演示与考核

| 要做的事 | 技能 |
| --- | --- |
| 制作可编辑教学 PPT | [ppt-master](skills/ppt-master/SKILL.md) |
| 给现有 PPT 加点击动画 | [pptx-motion-lite](skills/pptx-motion-lite/SKILL.md) |
| 制作设备与操作过程动画 | [teaching-process-animation](skills/teaching-process-animation/SKILL.md) |
| 画流程图与原理动态图 | [flowchart](skills/flowchart/SKILL.md) |
| 出学生卷与教师答案卷 | [exam-and-handout](skills/exam-and-handout/SKILL.md) |
| 把教材知识点做成思维导图 | [mindmap](skills/mindmap/SKILL.md) |
| 做实训评分表与学生自评表 | [practical-assessment-rubric](skills/practical-assessment-rubric/SKILL.md) |
| 把课后知识点做成复习卡 | [flashcard-generator](skills/flashcard-generator/SKILL.md) |
| 按时间点复盘公开课录像 | [watch](skills/watch/SKILL.md) |

### 写作与日常办公

| 要做的事 | 技能 |
| --- | --- |
| 润色通知、教案与教学案例 | [write](skills/write/SKILL.md) |
| 修改教研论文与课题材料 | [anti-defensive-writing](skills/anti-defensive-writing/SKILL.md) |
| 处理 Word、Excel、PPT 和 PDF | [document-processing](skills/document-processing/SKILL.md) |
| 配置教师 AI 工作环境 | [ai-environment-setup](skills/ai-environment-setup/SKILL.md) |

## 安装与维护

需要 Python 3.9+。在项目目录运行以下命令，安装 6 个常用技能：

```bash
python scripts/skillpack.py install --target workbuddy --profile core --apply
```

安装完整版可将 `core` 改为 `team`，已有同名技能会保留。各技能的公开来源与许可证见 [来源与许可](THIRD_PARTY.md)，目录与依赖见 [catalog.json](catalog.json)。

真实学生信息、学校内部材料和个人配置请保存在技能包之外。
