# wb云端日常

**项目版本：v1.0.1** · 内置运行包：`wb-helper` 1.8.4-local.1，基于上游 1.8.4

这是面向 WorkBuddy 用户的非官方配置笔记。仓库名为 `workbuddy-cloud-routine`，提供云端定时任务的部署步骤、提示词和排错方法。

把个人账号的积分签到、成长打卡、猫猫旅行和连续奖励状态检查交给 WorkBuddy 云端任务。本仓库提供部署说明、提示词和裁剪后的 `wb-helper` 运行脚本。项目内置的本机解密工具可以从当前已登录的 WorkBuddy 取得凭证并写入本地配置；它不把凭证上传到仓库或日志。安装不依赖上游 GitHub 仓库继续存在。

## 开始部署

1. **推荐：Agent 自动部署。** 在已登录的 WorkBuddy 桌面端打开新对话，复制 [桌面 Agent 提示词](prompts/desktop-agent.md) 代码块里的内容。Agent 会检查本机安装、准备文件、尝试上传并复查，最后交给你可直接复制的云端提示词。
2. **备用：手动部署。** 如果桌面端没有所需的资料库能力，或某一步不能由 Agent 完成，打开 [部署手册](docs/deployment.md)，从失败的步骤继续。已经确认到位的文件不用重新上传。
3. **已有部署：更新任务。** 将本版 1.8.4-local.1 的安装包和引导脚本上传到「我的资料」，有效凭证不用重传。再用 [云端任务提示词](prompts/cloud-task.md) 更新现有任务。默认每天 05:00 和 13:00 各运行一次。先用任务的测试执行功能验证一次，再等待定时触发。

**首次部署的前提：** 在已登录 WorkBuddy 的本机运行项目中的 [本机凭证工具](tools/refresh_token.py)，从当前账号的受保护凭据取得 access token 和 refresh token，并写入技能配置。已有可用配置可以直接复用；解密或写入失败时，Agent 应停在凭证准备阶段，不继续生成或上传凭证文件。

云端任务只做签到、打卡、正常的猫猫旅行派遣和领取、连续奖励状态检查。看到可兑换奖励只报告；不兑换、不抽奖、不补签，也不自动发消息领零钱。

## 部署文件从哪里来

| 文件 | 来源 |
| --- | --- |
| 部署说明和两份提示词 | 本仓库。若部署者没权限访问仓库，可由有权限的人提供说明和提示词。 |
| 实际运行的 `wb-helper` 脚本 | 来自本仓库的 [vendor/wb-helper](vendor/wb-helper/)。此前安装的原版应先备份，再用本项目版本替换。 |
| 取得两种 token 和写入本机配置 | 在项目根目录运行 [本机凭证工具](tools/refresh_token.py)。它从当前 WorkBuddy 登录态解密两种 token，再调用 [凭证写入工具](tools/write_wb_credentials.py) 写入本机技能配置。 |
| 凭证文件、安装包（bundle）和引导脚本（bootstrap） | 在部署者的电脑上生成或打包，再上传到部署者本人 WorkBuddy「我的资料」。凭证禁止从 GitHub 下载，也禁止上传到 GitHub。 |
| 云端每次运行使用的文件 | 从部署者本人的 WorkBuddy 资料库取得，不从本仓库或 GitHub Raw 下载。 |

项目版本与内置 `wb-helper` 及打包产物版本独立。更新仓库不会自动升级本机安装或改动云端任务。Git、Bash、Python 和 WorkBuddy 本身仍由用户环境提供。

## 致谢与上游许可

- 感谢 [ruilin365/WorkBuddy-helper](https://github.com/ruilin365/WorkBuddy-helper) 提供 `wb-helper` 的云端签到、资料库传包、凭证读写和部署流程。本项目以其 1.8.4 为基线，内置运行包移除了本机凭证获取脚本及调用，保留 [Apache License 2.0](vendor/wb-helper/LICENSE) 和[来源记录](vendor/wb-helper.source.json)。
- 感谢 [FXmonkey/workbuddy_auto_checkin](https://github.com/FXmonkey/workbuddy_auto_checkin) 提供本机凭证准备的备用思路。

此项目由社区独立整理，与 WorkBuddy 官方无隶属关系。仓库不保存用户凭证、登录日志或本机生成的安装包。

## 验证状态

2026-11-21 的实践确认了本机凭证导入和打包、用户手动上传凭证，以及 Agent 上传并复查安装包和引导脚本。当时 Agent 没有尝试上传凭证文件，云端又在 GitHub Raw 下载入口遇到 502。这里给出两处修正：桌面端明确调用资料库工具上传凭证，云端从个人资料库获取已上传的引导脚本。**这两条修正路径仍待真实 WorkBuddy 回执。**
