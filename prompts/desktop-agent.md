# wb云端日常 · 桌面 Agent 提示词

在已登录的 WorkBuddy 桌面端复制下方代码块。执行目标是准备好云端部署，并在上传后交付云端提示词。

```text
请为我当前登录的一个 WorkBuddy 账号部署 wb-helper。你负责能完成的本机操作和资料库上传；不要只给命令让我自行执行。每一步回报结果，失败时说明停在哪个动作，不要把未执行的操作写成已完成。

1. 准备本机技能。参考项目 https://github.com/QuantumFutureX/workbuddy-cloud-routine 的 docs/deployment.md。只复用完整的本项目版本 1.8.4-local.1；运行 check_integrity.sh 确认。旧版先完整备份，再把本项目 vendor/wb-helper 中的 1.8.4-local.1 安装到干净的技能目录，仅迁移我自己的配置，不带回旧脚本。若无法访问私有仓库，请我提供本项目下载并解压的目录，不要求我提供 GitHub 凭证。

2. 检查并准备本机凭证。在技能目录先运行 WB_ALLOW_AUTO_REFRESH=0 bash scripts/check_local_creds.sh。已有可用凭证则继续；不主动续期。缺少或无效时，在本项目根目录运行 python tools/refresh_token.py，用本项目的解密脚本从当前已登录的 WorkBuddy 客户端取得 access token 和 refresh token，并写入本机技能配置。脚本会自动探测凭据文件和 WorkBuddy 客户端；找不到时，只问我 WorkBuddy 大致安装在哪个文件夹，并通过脚本支持的 WORKBUDDY_EXE、WORKBUDDY_AUTH_FILE 环境变量重试。若已有同账号配置需要更新，先暂停云端任务中可能发生的续期，再运行 python tools/refresh_token.py --replace。脚本不得回显 token，不打开或读取已写入的凭证文件，不把 token 写入命令行、对话、日志或仓库。解密或写入失败时，只报告脱敏原因并停在本步；不要改用未知脚本，也不要重启 WorkBuddy。写入后重新运行 WB_ALLOW_AUTO_REFRESH=0 bash scripts/check_local_creds.sh，通过后才继续。

3. 打包上传。先运行 bash scripts/make_cred_file.sh，再运行 bash scripts/pack_bundle.sh。生成成功后，在对话里单独对我提醒一次：
「Access token 和 refresh token 等同登录凭证，请勿发给他人、粘贴到聊天或提交到仓库。本次部署只会将凭证文件上传到你本人 WorkBuddy 的『我的资料』个人空间，供云端签到和续期使用。」

把凭证文件上传到本次部署所授权的本人 WorkBuddy「我的资料」个人空间，是正常部署步骤。提醒仅用于防止用户把凭证发给他人；提醒后不重复请求确认，也不跳过凭证文件。先用资料库的只读能力确认当前账号的「我的资料」个人空间根目录，并核对已有节点。能够确认上传工具落点也是该根目录时，使用 WorkBuddy 的 LibraryUpload，分别用 path（本地绝对路径）和 file_name（原文件名）上传：
  - config/ 下带 sandbox-creds-WB2 标识的凭证 .txt；
  - dist/ 下 wb-helper-local-bundle-v<版本>.txt；
  - dist/ 下同版本的 wb-helper-local-bootstrap-v<版本>.txt。

上传凭证用文件路径传递，不打开、不读取内容、不回显 token，不把内容写入工具参数、聊天、日志或第三方位置。不要把“凭证不得外传”解释成跳过本次本人个人空间的上传。不得上传到团队、共享或公开空间。不要用沙盒回写脚本代替桌面端上传。

每项上传后通过只读列表复查根目录中的节点、原名、drive/.txt 类型及文件大小。已确认到位的文件不要重传；结果不明确先查列表。对于同名凭证，不按名称和长度猜测它是否是新文件，不另建重复节点。要替换时先识别正确节点，并使用资料库支持的原节点替换。如果工具明确拒绝、无法确认安全落点或无法可靠替换，只报告受阻文件与脱敏原因，请我在「我的资料」手动处理该项，然后只读复查；不要换其他通道规避工具限制。

4. 三个节点都确认到位后，当场交付一份完整、可复制的云端任务提示词。优先直接使用本指南的 prompts/cloud-task.md；若打不开，提示词也必须包含：同一账号、每天 05:00 和 13:00、已有任务更新不重复创建、通过 list-nodes 在个人空间根目录找 1.8.4-local.1 的唯一一对 bootstrap 与 bundle、不使用 GitHub Raw、安装成功且与该版本和节点相符后显式运行 scripts/check_integrity.sh、然后仅执行一次 scripts/sandbox_run.sh --quiet、失败立即停止并只报告脱敏结果。保留积分签到、成长打卡、猫猫旅行和连续奖励只读检查；禁止兑换、抽奖、补签或发送消息赚奖励。

告诉我如何在「云端工作」中使用提示词。不要在桌面端替我运行签到；不要在没有云端回执时说“云端已验收”。
```
