---
name: vocational-teacher
description: 职业教育教师与通用教学工作的技能总入口。用于跨教材提取、课程计划、Word教案、PPT课件、原理动画、试卷排版、班主任日常、教研论文写作与AI环境配置的综合任务，或老师不确定该选用哪个技能时做路由与衔接。明确单项任务直接读取对应技能，不为普通问答加载全量技能。
---

# 职业教育教师工作入口

按老师本次要交付的教学成果选择对应技能，只在需要时按需读取命中的子技能正文。全包技能清单与使用前提见 [场景与技能目录](references/skill-map.md)。如果目标电脑尚未安装某些同级技能，先按 README 与上手文档补齐，不假装已经调用。

## 快速选型路线

- **新手初次配置电脑与 AI 工具**：`ai-environment-setup`（按 Mac / Windows 与网络情况安装 WorkBuddy / Claude Code、ego Lite、Obsidian、Git 及钉钉/飞书接入）。
- **教材 PDF / 扫描资料转文本**：`convert-pdf-to-md` 提取图文为 Markdown；如同时涉及批量 `.docx` / `.xlsx` / PDF 拆分合并与 OCR，协同使用 `document-processing`。
- **授课计划、理实一体工作页、说课稿与比赛提问链**：`vocational-course-design`。
- **高职标准 Word 课堂教案**：`vocational-lesson-plan`（使用空白学校模板，强制校验首页 1 页 + 教案纸 2 页及以上、重复表头、字号下限、正文空格与环节间空行均匀度）。
- **教学课件与课堂动态演示**：先用 `ppt-master` 生成结构清晰、全原生可编辑的 `.pptx`；需要逐击动画提示时叠加 `pptx-motion-lite`。
- **工作原理与设备操作可视化**：面向课堂连续观察的三维/二维仿真视频用 `teaching-process-animation`（输出 HTML + MP4）；轻量网页交互概念图与流程图用 `flowchart`（输出单文件 HTML）。
- **阶段测验与实训考核单**：出题排版与学生/教师双卷分离用 `exam-and-handout`。
- **班主任工作、说课手卡与文字润色**：班会/评语脱敏起草/通知核查用 `homeroom-management`；讲稿做成单手可翻 A6 手卡用 `make-hand-cards`；日常文案润色与去 AI 腔用 `write`；教研论文、课题申报与教学成果提炼用 `anti-defensive-writing`。
- **公开课磨课录像与录音整理**：抽帧复盘用 `watch`；Apple Silicon Mac 本地离线中文录音转文字用 `local-sota-transcription`。
- **教学资料收集、笔记整理与培训报销**：网页正文转 Markdown 用 `defuddle`；联网平台资料检索用 `agent-reach`；Obsidian 笔记排版用 `obsidian-markdown`；外出培训/竞赛差旅报销单草稿用 `egolite-travel-reimbursement`。

## 跨技能衔接与材料边界

典型备课流水线示例：
`convert-pdf-to-md（抽教材） → vocational-course-design（定计划与工作页） → vocational-lesson-plan（出 Word 教案并 PDF 验页） → ppt-master + pptx-motion-lite（出可编辑带动画课件） → exam-and-handout（出随堂练习与答案分离卷）`

执行任何跨技能任务时遵守四条底线：

1. **学生资料净版原则**：给学生看的工作页、讲义、试卷、PPT 正文中，不得出现“本课件依据教材第×页编写”“供教师参考”或 AI 制作解释。
2. **真实材料与缺失值原则**：绝不编造学生姓名、分数、出勤、教材页码或国标参数；缺失成绩/缺勤如实标注待核。
3. **教学排版先验再交付**：教案、试卷、手卡等印刷品生成后必须跑对应的格式校验或打开预览页数、裁切与字号。
4. **隐私留在项目外**：个人常用课表路径、真实班级名册、账号凭据保存在教师本人指定的工作目录，不写入共享技能库。
