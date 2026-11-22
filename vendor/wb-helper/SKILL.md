---
name: wb-helper
slug: wb-helper
displayName: wb云端日常运行包
version: 1.8.4-local.1
branch: cloud-routine
description: 以已配置凭证执行本人 WorkBuddy 的积分签到、成长打卡、猫猫旅行和连续奖励只读查询。
compatibility: 本机准备配置及打包，云端从本人资料库读取凭证并执行。
---

# wb云端日常运行包

本文件由「wb云端日常」改写，基于 ruilin365/WorkBuddy-helper 1.8.4。上游许可见 [LICENSE](LICENSE)。

- 不从 WorkBuddy 客户端获取或解密凭证，不重启客户端。本机配置缺失或失效时停止，请用户用自己的本机凭证程序更新。
- 本机以 `WB_ALLOW_AUTO_REFRESH=0 bash scripts/check_local_creds.sh` 检查已准备的配置。检查通过后用 `scripts/make_cred_file.sh` 及 `scripts/pack_bundle.sh` 生成三份文件；只上传到当前用户本人 WorkBuddy 的「我的资料」，不显示凭证内容。
- 云端安装并通过 `scripts/check_integrity.sh` 后，用 `scripts/sandbox_run.sh --quiet` 执行一次。云端读取本人资料库提供的凭证，可以用已配置的 refresh token 续期，并将续期后的凭证回写本人资料库。续期失败就报告，不尝试本机取证。
- 只做积分签到、成长打卡、猫猫旅行的正常派遣与领取，以及连续奖励的只读查询。不兑换、不抽奖、不补签。
