# wb云端日常

这是面向 WorkBuddy 用户的非官方配置笔记。仓库名为 `workbuddy-cloud-routine`，提供云端定时任务的部署步骤、提示词和排错方法。

把个人账号的积分签到、成长打卡、猫猫旅行和连续奖励状态检查交给 WorkBuddy 云端任务。实际执行由上游 `wb-helper` 负责；本仓库只提供部署说明和提示词。

## 开始部署

1. **推荐：Agent 自动部署。** 在已登录的 WorkBuddy 桌面端打开新对话，复制 [桌面 Agent 提示词](prompts/desktop-agent.md) 代码块里的内容。Agent 会检查本机安装、准备文件、尝试上传并复查，最后交给你可直接复制的云端提示词。
2. **备用：手动部署。** 如果桌面端没有所需的资料库能力，或某一步不能由 Agent 完成，打开 [部署手册](docs/deployment.md)，从失败的步骤继续。已经确认到位的文件不用重新上传。
3. **已有部署：更新任务。** 如果凭证、安装包、引导脚本都已在「我的资料」，直接使用 [云端任务提示词](prompts/cloud-task.md) 更新现有任务。默认每天 05:00 和 13:00 各运行一次。先用任务的测试执行功能验证一次，再等待定时触发。

云端任务只做签到、打卡、正常的猫猫旅行派遣和领取、连续奖励状态检查。看到可兑换奖励只报告；不兑换、不抽奖、不补签，也不自动发消息领零钱。

## 致谢与上游许可

- 感谢 [ruilin365/WorkBuddy-helper](https://github.com/ruilin365/WorkBuddy-helper) 提供 `wb-helper` 的云端签到、资料库传包、凭证读写和部署流程。本指南参考的 1.8.4 提交采用 [Apache License 2.0](https://github.com/ruilin365/WorkBuddy-helper/blob/e5c9419bb8aebc3f1d3653bed5d96b50d2d371ea/LICENSE)。如将来分发其材料或修改版，应遵循许可条款，随附许可证、保留适用声明、标明改动，并在上游提供 `NOTICE` 时按规定随附相应内容。
- 感谢 [FXmonkey/workbuddy_auto_checkin](https://github.com/FXmonkey/workbuddy_auto_checkin) 提供本机凭证准备的备用思路。实践中另外修改了本地副本，才同时取得 access token 和 refresh token。未核实到该项目明确适用的开源许可证；本仓库只链接和概述其思路，不复制、改编分发其脚本，也不分发本地修改版。

本仓库仅收录自行编写的部署说明和提示词，不打包两个上游的脚本、文档或产物。实际使用 `wb-helper` 时，由用户或其 Agent 从上游取得。此项目由社区独立整理，与 WorkBuddy 官方无隶属关系。

## 验证状态

2026-11-21 的实践确认了本机凭证导入和打包、用户手动上传凭证，以及 Agent 上传并复查安装包和引导脚本。当时 Agent 没有尝试上传凭证文件，云端又在 GitHub Raw 下载入口遇到 502。这里给出两处修正：桌面端明确调用资料库工具上传凭证，云端从个人资料库获取已上传的引导脚本。**这两条修正路径仍待真实 WorkBuddy 回执。**
