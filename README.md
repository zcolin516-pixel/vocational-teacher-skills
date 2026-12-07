# 职业教育教师技能包

本项目汇集 **21 个面向职业院校与普通学科教师的实用技能**，覆盖新老师 AI 环境配置、课程设计与活页工单、高职标准 Word 教案（3 页及以上自动验页）、可编辑教学 PPT 与点击动画、三维/网页教学原理演示、试卷双卷分离排版、班主任日常管理、说课手卡、PDF/文档处理与公开课录像复盘。只收录通用流程、公开参考资料和空白模板。

## 固定下载入口

- [下载核心版（9 个技能）](https://github.com/zcolin516-pixel/vocational-teacher-skills/releases/latest/download/vocational-teacher-skills-core.zip)
- [下载完整版（21 个技能）](https://github.com/zcolin516-pixel/vocational-teacher-skills/releases/latest/download/vocational-teacher-skills-team.zip)
- [下载 GitHub 主分支源码](https://github.com/zcolin516-pixel/vocational-teacher-skills/archive/refs/heads/main.zip)

日常备课和班主任工作可先用核心版。需要手卡、教学动画、录像复盘等扩展技能时，下载完整版。

## 怎么使用

将解压后的项目目录交给已安装好的 WorkBuddy、Claude Code、Codex 或其他可读技能的 agent，直接这样发消息：

> 请先读 AGENTS.md，按职业教育教师工作入口帮我完成这项教学任务：……

明确单个需求时，也可以直接让 agent 读取 `skills/技能名/SKILL.md`。首次配置电脑与日常开箱指令请看 [同事上手指南](docs/同事上手.md)。

## 按教学场景找技能

| 教学与办公场景 | 技能 | 收录档位 |
| --- | --- | --- |
| 职业教育教师工作总入口 | [vocational-teacher](skills/vocational-teacher/SKILL.md) | 核心 (`core`) |
| 教师 AI 环境与知识库配置 | [ai-environment-setup](skills/ai-environment-setup/SKILL.md) | 核心 (`core`) |
| 高职标准 Word 课堂教案 | [vocational-lesson-plan](skills/vocational-lesson-plan/SKILL.md) | 核心 (`core`) |
| 授课计划、理实工单与赛课说课 | [vocational-course-design](skills/vocational-course-design/SKILL.md) | 核心 (`core`) |
| SVG 转可编辑教学 PPT | [ppt-master](skills/ppt-master/SKILL.md) | 核心 (`core`) |
| 试卷命题排版与学生/教师双卷分离 | [exam-and-handout](skills/exam-and-handout/SKILL.md) | 核心 (`core`) |
| 班主任班会、评语脱敏与日常核对 | [homeroom-management](skills/homeroom-management/SKILL.md) | 核心 (`core`) |
| 通知、教学案例润色与去 AI 腔 | [write](skills/write/SKILL.md) | 核心 (`core`) |
| 教材与资料 PDF 转 Markdown | [convert-pdf-to-md](skills/convert-pdf-to-md/SKILL.md) | 核心 (`core`) |
| 给现有 PPTX 加原生点击动画 | [pptx-motion-lite](skills/pptx-motion-lite/SKILL.md) | 扩展 (`team`) |
| 课程设备/原理过程仿真动画（HTML + MP4） | [teaching-process-animation](skills/teaching-process-animation/SKILL.md) | 扩展 (`team`) |
| 流程图、概念图与原理交互动画（HTML） | [flowchart](skills/flowchart/SKILL.md) | 扩展 (`team`) |
| 说课稿与发言稿 A6 手卡自动排版 PDF | [make-hand-cards](skills/make-hand-cards/SKILL.md) | 扩展 (`team`) |
| 教研论文、课题申报与教学成果提炼 | [anti-defensive-writing](skills/anti-defensive-writing/SKILL.md) | 扩展 (`team`) |
| Word / Excel / PPTX / PDF 综合处理 | [document-processing](skills/document-processing/SKILL.md) | 扩展 (`team`) |
| 公开课与实训录像抽帧及时间点复盘 | [watch](skills/watch/SKILL.md) | 扩展 (`team`) |
| Apple Silicon Mac 本地中文录音转写 | [local-sota-transcription](skills/local-sota-transcription/SKILL.md) | 扩展 (`team`) |
| Obsidian 教学笔记格式整理 | [obsidian-markdown](skills/obsidian-markdown/SKILL.md) | 扩展 (`team`) |
| 网页教学资料正文转 Markdown | [defuddle](skills/defuddle/SKILL.md) | 扩展 (`team`) |
| 联网教研检索与公开平台资料读取 | [agent-reach](skills/agent-reach/SKILL.md) | 扩展 (`team`) |
| 外出培训、竞赛差旅报销单草稿助手 | [egolite-travel-reimbursement](skills/egolite-travel-reimbursement/SKILL.md) | 扩展 (`team`) |
| 钉钉消息、文档、表格与日历协作 | [钉钉 CLI 官方站](https://open.dingtalk.com/dingtalk-cli) | 外部官方工具 |

## 安装与打包

需要 Python 3.9+（Windows 使用 `python`，macOS / Linux 使用 `python3`）。安装脚本只复制技能正文和资源，不会修改已有同名技能、不会自动安装第三方软件或登录个人账号。

```bash
python scripts/skillpack.py list --profile core
python scripts/skillpack.py check
python scripts/privacy_check.py
python scripts/skillpack.py doctor
python scripts/skillpack.py install --target workbuddy --profile core
python scripts/skillpack.py install --target workbuddy --profile core --apply
python scripts/skillpack.py package
```

- `core` 档位包含 9 个日常最高频技能；`team` 档位包含全部 21 个随附技能。
- `--target` 支持 `workbuddy`、`agents`、`codex`、`claude`，也可以用 `--directory` 指定目录。
- 只安装单个技能可用 `--skill vocational-lesson-plan`，脚本会自动补齐其声明的依赖技能。安装后新开或重载 agent 会话即可使用。
- 打包输出在本地 `dist/` 目录，打包前会再次校验压缩包完整性与隐私规则。

## 重点教学技能怎么用

### 1. 高职标准 Word 教案（3 页及以上自动验页）

老师只需要给出教材章节、课题、课时数和教师姓名（或发来旧课件/教材 PDF），直接对 agent 说：

> 用 vocational-lesson-plan 按 2 课时 90 分钟帮我做这节课的教案，注意正文空格、首页 1 页、教案纸从第 2 页页首开始、整份教案至少 3 页，并用 WPS 验页。

`vocational-lesson-plan` 内置空白学校模板（其他院校老师可随时替换 `assets/lesson-plan-template.docx` 并加 `--school ""` 校验），自动对齐表 2 教学安排与表 5 教案纸分钟数，拦截汉字间脏空格、缩字号凑页数、末尾集中堆空行和学生材料中误写的 AI 制作解释。

### 2. 课程设计与实训工作页、试卷双卷分离

- 编排学期授课计划、理实一体活页工单和公开课说课稿时，使用 `vocational-course-design`，自带学时闭合校验与学生净版禁词检查。
- 命制测验卷与随堂练习时，使用 `exam-and-handout` 一键输出“学生卷 + 教师答案卷”两份标准 Word（黑体标题、宋体正文），避免学生卷误泄答案，并去掉“三选一”等模糊表述。

### 3. 课堂 PPT 与教学演示动画

- 教学课件统一用 `ppt-master` 生成全元素可编辑的 `.pptx`；需要逐击讲解流程时叠加 `pptx-motion-lite`。
- 需要展示设备内部结构与因果联动过程时，用 `teaching-process-animation` 输出 16:9 演示动画视频；只需要快速概念图或原理流向演示时，用 `flowchart` 生成单文件交互 HTML。

## 隐私边界与维护

真实学生名单、成绩表、请假记录、学校内部公文、个人路径与账号凭据绝不放入本仓库或压缩包，均在各自本机项目外目录处理。

公开来源、许可证与适配说明见 [catalog.json](catalog.json)、[许可与来源说明](THIRD_PARTY.md) 和 [来源核对记录](docs/来源更新记录.md)。增改技能后运行 `python scripts/skillpack.py sync-hashes`（如改了文件），再执行 `check`、`privacy_check.py` 与 `package` 验证。
