# 场景与技能目录

按教师要交付的教学或班主任成果选择技能，按需读取对应技能入口，不一次性加载全部文档。

| 场景 | 技能入口 | 运行条件与说明 |
| --- | --- | --- |
| AI 工作环境配置 | [ai-environment-setup](../../ai-environment-setup/SKILL.md) | Mac / Windows；按网络条件配好 agent、Obsidian、Git 与钉钉/飞书 |
| 高职标准 Word 教案 | [vocational-lesson-plan](../../vocational-lesson-plan/SKILL.md) | Python (`python-docx`)；支持 WPS / LibreOffice 自动验页（3页及以上） |
| 授课计划、工单与说课稿 | [vocational-course-design](../../vocational-course-design/SKILL.md) | 内含学时闭合与学生净版校验脚本；适配理实一体与比赛说课 |
| SVG 转可编辑教学 PPT | [ppt-master](../../ppt-master/SKILL.md) | Python 虚拟环境与 `requirements.txt`；全原生可编辑 `.pptx` |
| PPTX 原生点击动画 | [pptx-motion-lite](../../pptx-motion-lite/SKILL.md) | Python 标准库；给现有 PPTX 加 PowerPoint / WPS 点击揭示动画 |
| 教学过程仿真动画 | [teaching-process-animation](../../teaching-process-animation/SKILL.md) | Playwright、ffmpeg；交付 16:9 网页动画与 MP4 |
| 教学流程图与原理动态图 | [flowchart](../../flowchart/SKILL.md) | 零构建依赖；生成单文件交互动画 HTML |
| 试卷命题排版与双卷分离 | [exam-and-handout](../../exam-and-handout/SKILL.md) | Python (`python-docx`)；自动区分学生卷与教师答案卷 |
| 班主任班会、评语与日常核对 | [homeroom-management](../../homeroom-management/SKILL.md) | 无外置依赖；评语脱敏起草，清单不编造人数与名单 |
| 讲稿与说课 A6 手卡 | [make-hand-cards](../../make-hand-cards/SKILL.md) | Python + Playwright；自动按句读分页并生成 A4 横向手风琴折 PDF |
| 通知、案例润色与去 AI 腔 | [write](../../write/SKILL.md) | 含中英文标点与中英混排校验脚本 |
| 教研论文与课题申报优化 | [anti-defensive-writing](../../anti-defensive-writing/SKILL.md) | 无外置依赖；聚焦优势叙事与申报材料压缩 |
| 教材与文档 PDF 转 Markdown | [convert-pdf-to-md](../../convert-pdf-to-md/SKILL.md) | Python (`markitdown`、`pymupdf`)；自动提取正文与插图 |
| Word / Excel / PDF 综合处理 | [document-processing](../../document-processing/SKILL.md) | Python / Pandoc 等按需工具；批量合并、拆分、OCR 与格式转换 |
| 公开课与实训录像复盘 | [watch](../../watch/SKILL.md) | Python、ffmpeg、ffprobe；支持抽帧与时间戳定位 |
| 本地中文课堂/教研录音转写 | [local-sota-transcription](../../local-sota-transcription/SKILL.md) | 仅 Apple Silicon Mac；uv 与本地离线模型按需配置 |
| Obsidian 教学笔记格式 | [obsidian-markdown](../../obsidian-markdown/SKILL.md) | 搭配 Obsidian 个人教学知识库使用 |
| 网页教学文章转 Markdown | [defuddle](../../defuddle/SKILL.md) | Defuddle CLI 按需安装 |
| 联网教研检索与资料读取 | [agent-reach](../../agent-reach/SKILL.md) | 优先当前已配置连接器与 ego Lite 浏览器 |
| 教师外出培训差旅报销 | [egolite-travel-reimbursement](../../egolite-travel-reimbursement/SKILL.md) | ego Lite (`ego-browser`)；本人界面扫码登录，默认存草稿不提交 |
| 钉钉消息、文档与表格协作 | [钉钉 CLI 官方站](https://open.dingtalk.com/dingtalk-cli) | 外部官方工具；按官网安装授权后统一使用 `dws` |
