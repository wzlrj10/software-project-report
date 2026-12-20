# 软件项目实训报告 Skill

从软件项目的源码、页面和测试记录整理实训报告。支持起草 Markdown、检查已有报告遗漏的功能、准备原色界面截图和白底代码图，以及用 Pandoc 导出可编辑 Word。

Word 默认全篇纵向。宽图和宽表按纵向正文栏拆分或重排。核心功能配多段源码，说明不同步骤和关键分支。

## 安装

将整个仓库克隆到 Codex 的 Skill 目录。默认路径示例使用 `.agents/skills`。也可以放进项目的 `.agents/skills` 随项目使用。

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/wzlrj10/software-project-report.git "$HOME/.agents/skills/software-project-report"
```

```powershell
$skillDir = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $skillDir | Out-Null
git clone https://github.com/wzlrj10/software-project-report.git (Join-Path $skillDir 'software-project-report')
```

在 Codex 中用 `$software-project-report` 调用。若当前会话没有刷新技能列表，可开启新会话。Word 转换使用 Pandoc，结构核对脚本还需要 Python 3。目录与分页检查需要可用的文档编辑或渲染工具。

## 使用示例

> `$software-project-report` 参考我提供的目录和封面格式，从当前仓库写一份软件实训报告。核对项目实际功能，先交 Markdown。

> `$software-project-report` 检查这份报告还有哪些功能没有写。请补上权限、后台任务和失败分支，配真实界面和关键代码图，待验证的位置标明。

> `$software-project-report` 把当前报告导成全文纵向的 Word。保留正文和图表，更新目录，再检查各节方向、图题、长表和页码。

- [Skill 入口](SKILL.md)
- [功能盘点表](assets/feature-inventory.md)与[报告骨架](assets/report-outline.md)
- [功能证据与配图](references/evidence-and-figures.md)
- [数据流图绘制与导出](references/data-flow-diagrams.md)，附[上下文图](assets/dfd/reservation-context.png)和[展开图](assets/dfd/reservation-detail.png)
- [Pandoc 和 Word 导出](references/pandoc-and-word.md)
- [Word 导出结构核对脚本](scripts/check_docx.py)

## 许可证

本项目中由项目作者拥有授权权利的技能文档、模板、脚本和自制示例采用 [MIT + NO CLAUDE（MITNC-1.0）](LICENSE)。第三方材料沿用各自的许可。
