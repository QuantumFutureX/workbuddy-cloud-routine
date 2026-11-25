# wb云端日常 · 部署手册

优先用 [桌面 Agent 提示词](../prompts/desktop-agent.md)。手动模式使用同一套文件、资料库位置和云端任务；只接手 Agent 未完成的步骤。

## 1. 准备本机技能

需要已登录的 WorkBuddy 桌面端、同账号可用的「我的资料」和「云端工作」，以及 Git、Bash 和 Python 3。Windows 用 Git Bash 执行命令。

先检查 `~/.workbuddy/skills/wb-helper`。只有已安装本项目的 **1.8.4-local.1** 且完整性检查通过时才直接复用。旧版本先备份整个目录，再把本项目脚本装到干净的目标目录，仅迁移你自己的配置，不把旧脚本复制回来。首次安装只获取本项目：

```bash
git clone https://github.com/QuantumFutureX/workbuddy-cloud-routine.git &&
  cd workbuddy-cloud-routine
```

在仓库根目录运行以下命令，只安装 Git 记录的内置 **1.8.4-local.1** 文件：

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

## 2. 准备本机凭证

从技能目录先做不续期的本机检查：

```bash
WB_ALLOW_AUTO_REFRESH=0 bash scripts/check_local_creds.sh
```

通过就复用。失败时，在项目根目录运行本项目附带的本机凭证工具：

```bash
python tools/refresh_token.py
```

工具会定位当前用户的 WorkBuddy 凭据与客户端，在同一个受控进程中解密 access token 和 refresh token，并调用 [write_wb_credentials.py](../tools/write_wb_credentials.py) 写入本机技能配置。脚本不显示 token，也不重启 WorkBuddy。既有云端任务在运行时，不要同时在本机和云端各自续期同一份凭证；续期会轮换 refresh token。

已有同账号配置需要更新时，先暂停云端任务中可能发生的续期，再运行 `python tools/refresh_token.py --replace`。工具会拒绝覆盖另一账号的配置。若找不到 WorkBuddy，可先从快捷方式的「打开文件所在的位置」确认安装目录；Agent 只需询问大致文件夹，例如「D 盘 Apps 里的 WorkBuddy 文件夹」，再通过 `WORKBUDDY_EXE` 指定客户端路径。找不到凭据文件时可通过 `WORKBUDDY_AUTH_FILE` 指定。access token 用于签到，refresh token 用于续期；缺一项或解密失败就停在本机准备阶段。

默认写入 `~/.workbuddy/skills/wb-helper/config/` 下的 `token`、`refresh_token` 和 `user_id`，不显示凭证内容。已有文件时默认停止；要更新同账号凭证，先暂停并行续期，明确指定 `--replace`（函数参数为 `replace=True`）。Windows 应使用当前用户私有目录及权限；不要指定共享目录。写完再执行本节开头的检查，确认可用后进入第三步。

### 从已有的本机凭证来源导入（备用）

如果获授权的本机程序已经在内存里拿到了两种 token，也可直接调用 [write_wb_credentials.py](../tools/write_wb_credentials.py) 的 `write_credentials(access_token, refresh_token)`。也可由本机程序通过标准输入传给 `python tools/write_wb_credentials.py`：JSON 键为 `access_token`、`refresh_token`，`user_id` 可省略（默认用 access token 的 `sub`）。不要把实际值粘贴进命令或聊天。写入工具不联网，不负责登录、获取或解密凭证。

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

三个文件确认到位后，复制 [云端任务提示词](../prompts/cloud-task.md) 的代码块，在「云端工作」里用于每天 05:00 和 13:00 的两条任务，确认界面显示的是你的本地时区。已有相同任务就更新，避免重复建任务。若应用需要逐条设置时间，把同一份运行指令分别粘贴到两个任务。此前已上传原版 1.8.4 的部署，需要上传新版本配对的 bundle 与 bootstrap，不用重传仍然有效的凭证。

首次验证用任务的测试执行功能，完整走一遍「资料库取引导脚本 → 安装 → 完整性检查 → 签到」。测试会执行真实账号业务，手动触发一次即可。只看到装包成功或目录存在，不能算签到成功。

## 5. 失败时从哪里继续

| 现象 | 下一步 |
| --- | --- |
| 凭证文件已生成，但没有上传回执 | 先看工具记录有没有对该文件发出上传请求。没有调用且目标确认无误时，让 Agent 按路径上传；明确拒绝后才手动接手。 |
| 上传回执不明确 | 只读查看根目录；能确认节点已到位就继续，否则不要连续重传。 |
| 旧提示词报 GitHub Raw 502 | 确认本人资料库已有本版 1.8.4-local.1 的配套文件和有效凭证，再替换两条任务的提示词。若只有旧版包，则先上传本版。 |
| 找不到同版本的引导脚本和安装包 | 检查根目录、文件类型、版本号和重名节点。补齐一致的一对后再运行。 |
| 安装阶段或完整性检查失败 | 停在安装阶段，不读凭证、不运行签到；先核对包来源和版本。 |
| 签到阶段提示凭证无效、会话失效或需要重新登录 | 恢复本人登录，重新运行 `python tools/refresh_token.py --replace`，检查通过后替换个人资料库中的失效凭证。 |

上游 1.8.4 的 bootstrap 在 bundle 含 SHA-256 元数据时校验压缩载荷，元数据缺失时会警告后跳过。应使用从核对过的上游副本正常生成的配套文件；云端见到缺哈希或完整性异常不得继续签到。安装后的 `check_integrity.sh` 是上游的安装检查，不是对 bootstrap 自身的来源认证。
