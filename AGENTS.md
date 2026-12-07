# 职业教育教师技能包

本项目只维护可复用的教学与办公技能、公开参考资料和空白模板。`skills/` 存放技能正文与资源，`catalog.json` 记录用途、公开来源、依赖、文件数与内容哈希。

## 使用入口

- 跨备课、教案、课件、试卷排版或班主任事务的综合任务，先读 `skills/vocational-teacher/SKILL.md`，再按场景读取具体技能。
- 明确单项需求时直接读取对应 `skills/技能名/SKILL.md`，按用户当次提供的教材、课表、表格与权限执行。
- 运行软件检查、登录态、WPS/LibreOffice 导出能力在使用相应技能时现场核验；仓库完整性检查通过不代表目标电脑已具备对应运行时。

## 隐私与教学材料规范

- 真实学生姓名、学号明细、成绩单原件、请假与家庭信息、班级群标识、个人笔记本目录、账号凭据和本机绝对路径不得进入本项目或分发包。
- 样例学生名单、班级与联系信息必须使用虚构占位内容；示例邮箱仅用 `example.com` 等保留域名。
- 个人历史习惯、常用课表路径或个性化设置保存在使用者自己的项目外目录；项目内仅保留空白模板与 `local-config.example.md`。
- 学生使用的讲义、实训工单、工作页、试卷与课堂 PPT 正文中，不得出现“依据某教材第几页编写”“给教师的备课说明”“本文由AI生成”等制作过程解释；教师备用提示与验收说明放入独立教师材料或脚本检查输出。
- 真实缺失数据（缺考、缓考、未交、未测、待查）必须保留原样，绝不编造学生成绩、名次、教材页码、实验参数或公文文号。
- 打包与提交前必须执行完整性检查与隐私检查，不得为通过检查而删减规则。

## 工具与交付

- 全程使用中文沟通；涉及教案、试卷等正式印刷件时，同时确认分页、字号与空格/排版效果。
- 高职标准 Word 教案优先使用 `vocational-lesson-plan` 与其空白模板并执行 `check_lesson_plan.py` 校验（首页 1 页 + 教案纸第 2 页起共 3 页及以上）。
- 教学演示 PPT 统一使用 `ppt-master`，需要课堂逐步点击动画时配合 `pptx-motion-lite`。
- 钉钉协作按[钉钉 CLI 官方站](https://open.dingtalk.com/dingtalk-cli)说明由本人安装授权后使用 `dws`，本项目不随附钉钉产品技能副本。
- 浏览器自动化优先使用 ego Lite（`ego-browser`）；登录扫码与二次确认由教师本人在界面完成，不索取密码或验证码。

## 管理命令

Windows 请使用 `python`，macOS / Linux 请使用 `python3`：

```bash
python scripts/skillpack.py list
python scripts/skillpack.py check
python scripts/privacy_check.py
python scripts/skillpack.py doctor
python scripts/skillpack.py install --target workbuddy --profile core
python scripts/skillpack.py package
```

安装命令默认只预览；追加 `--apply` 后复制文件，且不覆盖目标目录中已有的同名技能。修改任意技能正文或资源后，执行 `python scripts/skillpack.py sync-hashes`（或手动更新 `catalog.json`），再运行 `check` 与 `privacy_check.py`。
