# 工具、协作、写作与职映开发技能

七个技能分别安装。选中一个目录即可，彼此无需一同启用。

| 用途 | 安装目录 | 使用前要知道 |
| --- | --- | --- |
| 查找或搭建软件命令行入口 | [cli-anything-local](skills/cli-anything-local/) | 按需对接 CLI-Hub 或 CLI-Anything，仓库没有内置这些外部程序。 |
| 核对获授权的应用版本 | [rea-local](skills/rea-local/) | 依赖单独安装的官方技能和本机工具，沿用原有授权范围。 |
| 为求职产品准备需求和交付资料 | [zhiying-site-builder](skills/zhiying-site-builder/) | 包含需求、设计、架构和验收模板。 |
| 演练六阶段网页开发流程 | [zhiying-webdev](skills/zhiying-webdev/) | 原 zhiying-webdev-skill 中声明的技能名。Python 原型只演示流程状态，未接入生成与部署服务。 |

## 独立模块与案例

各目录保留自己的源码、使用说明及许可。请在所选子目录中安装依赖、运行或测试，避免混用环境和本地数据。 安装技能时单独复制对应目录，保留原名和全部参考文件。

- [agent-work-boundaries](skills/agent-work-boundaries/)　Agent 工作边界：项目记录、交接摘要与独立协作的可核验工作流。
- [client-intelligence-platform](skills/client-intelligence-platform/)　客户资讯平台定制Skill：从需求到本地资讯网站的工作流与交付资料预检。
- [plainspoken-undercurrent](skills/plainspoken-undercurrent/)　中文叙事修订Skill与零依赖表层文本分析器，保留事实和创作边界。


## 安装一个技能

下载仓库，进入 `skills`，把需要的整个子文件夹复制到宿主的技能目录。保留 `SKILL.md`、参考文件与相对路径。已有同名安装时先比较版本，避免覆盖个人修改。按宿主要求重新加载技能，查看说明中的依赖是否已安装。

例如准备求职网站的需求清单，可选 `zhiying-site-builder`，从 `references/00_intake_checklist.md` 核实受众、材料和交付目标。只想查看流程状态时，可进入 `skills/zhiying-webdev` 运行 `python -X utf8 src/index.py --help`。

已安装的独立副本仍可继续使用。使用旧仓库地址的安装脚本需要更新为当前仓库及上表对应子目录。原四项技能与本轮新增的三项技能分开安装，许可和来源说明按目录保留。根目录采用 MIT 许可，外部依赖和第三方资料以各自许可为准。

[迁移版本与 Git 目录校验值](SOURCES.md)

## 七组复核入口

范围检查命令新增 handoff，客户清单预检新增 pendingByOwner，叙事报告新增 occurrences。职映原型可运行 `python skills/zhiying-webdev/src/index.py --practice-missing tests`。另见 [命令选择](skills/cli-anything-local/review.md)、[版本核对](skills/rea-local/review.md)、[十张模板的共同旅程](skills/zhiying-site-builder/review.md)。
