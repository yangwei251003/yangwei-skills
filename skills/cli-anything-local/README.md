# CLI 工具发现与构建入口

本地定制的入口Skill，区分查找已有CLI和为软件构建CLI两类任务。

![工作流示意，非软件截图](docs/workflow.svg)

## 安装与使用

这是支持`SKILL.md`的AI Agent宿主使用的技能包，技术栈为Markdown。将完整目录以`cli-anything-local`为名放入宿主指定的用户技能目录，保持相对结构并按宿主方式重新加载。模型、文件权限和实际工具由宿主提供。

调用示例：

> 用 $cli-anything-local 先检查我给出的软件已有的API/CLI；若有实际能力缺口，再按官方方法评估工具。

## 范围与文件

只分发本地编写的路由说明，不打包CLI-Hub、CLI-Anything及其技能库。实际能力、安装和软件操作需按对应上游文档与当前宿主核实。

方法入口参考[HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything)，该上游采用[Apache-2.0](https://github.com/HKUDS/CLI-Anything/blob/main/LICENSE)。本仓库MIT仅覆盖本地新增的入口说明与示意图；不改变上游许可。CLI-Hub需另行安装并遵守其实际发行版的许可，本包没有捆绑它。

`SKILL.md`保留完整定制工作流，`docs/workflow.svg`展示步骤，`CHANGELOG.md`记录归档变化。第三方工具、个人配置、账号、原始用户文件和运行输出不在包内。自有文字采用[MIT](LICENSE)，不会重新许可上游软件。

## 验证与后续

2026-10-26：核对原文完整性，替换机器专属路径，检查Markdown结构与隐私。没有执行新的完整宿主会话、文件转换、工具安装或程序分析，图示也不代表这些功能已经实测。后续应针对实际宿主与具体文件补充可复现案例。
