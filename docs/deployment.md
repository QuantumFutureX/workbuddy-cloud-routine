# wb云端日常 · 部署手册

优先用 [桌面 Agent 提示词](../prompts/desktop-agent.md)。手动模式使用同一套文件、资料库位置和云端任务；只接手 Agent 未完成的步骤。

## 1. 准备本机技能

需要已登录的 WorkBuddy 桌面端、同账号可用的「我的资料」和「云端工作」，以及 Git、Bash 和 Python 3。Windows 用 Git Bash 执行命令。

先检查 `~/.workbuddy/skills/wb-helper`。已有兼容安装且完整性检查通过就复用。若需替换，先保留旧目录和 `config/`；下面的新装命令遇到已存在的目标目录会停止。首次安装只获取本项目：

```bash
git clone https://github.com/QuantumFutureX/workbuddy-cloud-routine.git &&
  cd workbuddy-cloud-routine
```

在仓库根目录运行以下命令，只安装 Git 记录的内置 **1.8.4** 文件：

```bash
target="$HOME/.workbuddy/skills/wb-helper"
set -o pipefail
test ! -e "$target" &&
  mkdir -p "$target" &&
  (git archive HEAD:vendor/wb-helper | tar -xf - -C "$target")
```

如果 Agent 无法访问私有仓库，可由有权限的用户从本仓库下载 ZIP、解压后交给 Agent。先确认目标目录不存在，再把解压目录里的 `vendor/wb-helper/` 完整复制到上述技能目录，包括隐藏文件。无需访问原上游，也不要发送 GitHub 凭证。

进入安装目录并检查，检查失败就停在本步：

```bash
cd "$HOME/.workbuddy/skills/wb-helper"
bash scripts/check_integrity.sh
```

## 2. 确认本机凭证可用

从技能目录先做不续期的本机检查：

```bash
WB_ALLOW_AUTO_REFRESH=0 bash scripts/check_local_creds.sh
```

通过就复用。如果需要授权刷新或重新取证，参照[仓库内的原版部署手册第二章](../vendor/wb-helper/DEPLOY.md#二本机取凭证)；之后回到本指南完成上传和云端创建。内置 `wb-helper` 自动取证成功后会直接写入本机配置。预检失败就保留现场；确实需要重启应用时，先保存工作。既有云端任务在运行时，不要同时在本机和云端各自续期同一份凭证；续期会轮换 refresh token。

如果预检报「未定位到 WorkBuddy.exe」，Agent 应问用户 WorkBuddy 大致装在哪个文件夹，例如「D 盘 Apps 里的 WorkBuddy 文件夹」，然后到该位置核对 `WorkBuddy.exe`。手动部署时，可从 WorkBuddy 快捷方式的「打开文件所在的位置」确认安装文件夹。确认位置后，只按内置脚本支持的方式再预检一次；如果仍无法使用该路径，报告仍卡在本机取证，不强行重启应用。长期云端运行使用两种凭证：access token 用于签到，refresh token 用于续期。只取得前者时不要写成已支持自动续期。

### 已有自己的本机取证程序

如果你自己的程序已经在内存里拿到了两种 token，可调用本仓库 [write_wb_credentials.py](../tools/write_wb_credentials.py) 的 `write_credentials(access_token, refresh_token)`，取代原来打印 token 的代码。也可由本机程序通过标准输入传给 `python tools/write_wb_credentials.py`：JSON 键为 `access_token`、`refresh_token`，`user_id` 可省略（默认用 access token 的 `sub`）。不要把实际值粘贴进命令或聊天。写入工具不负责登录或取证，也不联网。

默认写入 `~/.workbuddy/skills/wb-helper/config/` 下的 `token`、`refresh_token` 和 `user_id`，不显示凭证内容。已有文件时默认停止；要更新同账号凭证，先暂停并行续期，明确指定 `--replace`（函数参数为 `replace=True`）。Windows 应使用当前用户私有目录及权限；不要指定共享目录。写完再执行本节开头的检查，确认可用后进入第三步。

## 3. 打包、上传和复查

在技能目录执行，任一命令失败就停止：

```bash
bash scripts/make_cred_file.sh &&
  bash scripts/pack_bundle.sh
```

Access token 和 refresh token 等同登录凭证。不要粘贴到对话、发给他人或提交到 GitHub。本流程只将凭证文件上传到**本人 WorkBuddy「我的资料」个人空间根目录**，供云端签到和续期使用。

| 本地文件 | 用途 |
| --- | --- |
| `config/重要凭证，切勿分享和发给别人！！！sandbox-creds-WB2.txt` | 云端读取的凭证 |
| `dist/wb-helper-local-bundle-v<版本>.txt` | 技能安装包 |
| `dist/wb-helper-local-bootstrap-v<版本>.txt` | 云端引导脚本 |

手动上传：进入「资料库 → 我的资料」个人空间根目录，选择「上传文件」。只上传尚未确认到位的文件，保留原名，上传为原样可下载的 `.txt` 文件，不转换成在线文档或页面。无需上传 `.sha256` 文件。同版 bundle 和 bootstrap 一起上传。上传后复查文件名、类型和大小；界面省略标题末尾的 `.txt` 时，仍应确认它是原样可下载的文件。

不确定上传是否成功时，先刷新列表确认。首次部署发现同名凭证时，不凭名称或大小判断它是新凭证，也不要再上传一份制造重名。若正在更换凭证，先明确要替换哪个节点；用资料库支持的原节点替换功能。无法可靠替换时，先在个人资料库内人工处理并复查，恢复为唯一可用凭证。无需下载或打开凭证来验证它的内容。

## 4. 在云端工作中启用

三个文件确认到位后，复制 [云端任务提示词](../prompts/cloud-task.md) 的代码块，在「云端工作」里用于每天 05:00 和 13:00 的两条任务，确认界面显示的是你的本地时区。已有相同任务就更新，避免重复建任务。若应用需要逐条设置时间，把同一份运行指令分别粘贴到两个任务。

首次验证用任务的测试执行功能，完整走一遍「资料库取引导脚本 → 安装 → 完整性检查 → 签到」。测试会执行真实账号业务，手动触发一次即可。只看到装包成功或目录存在，不能算签到成功。

## 5. 失败时从哪里继续

| 现象 | 下一步 |
| --- | --- |
| 凭证文件已生成，但没有上传回执 | 先看工具记录有没有对该文件发出上传请求。没有调用且目标确认无误时，让 Agent 按路径上传；明确拒绝后才手动接手。 |
| 上传回执不明确 | 只读查看根目录；能确认节点已到位就继续，否则不要连续重传。 |
| 旧提示词报 GitHub Raw 502 | 如果三份文件都在本人资料库，直接替换两条任务的提示词；先复查文件，无需重新打包上传。 |
| 找不到同版本的引导脚本和安装包 | 检查根目录、文件类型、版本号和重名节点。补齐一致的一对后再运行。 |
| 安装阶段或完整性检查失败 | 停在安装阶段，不读凭证、不运行签到；先核对包来源和版本。 |
| 签到阶段提示凭证无效、会话失效或需要重新登录 | 按上游方法恢复本人登录，再检查或重新导入凭证。对确认失效的凭证进行替换，不能用重复签到代替凭证修复。 |

上游 1.8.4 的 bootstrap 在 bundle 含 SHA-256 元数据时校验压缩载荷，元数据缺失时会警告后跳过。应使用从核对过的上游副本正常生成的配套文件；云端见到缺哈希或完整性异常不得继续签到。安装后的 `check_integrity.sh` 是上游的安装检查，不是对 bootstrap 自身的来源认证。
