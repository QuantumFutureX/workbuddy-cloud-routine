"""Write already available WorkBuddy credentials locally, without echoing them."""

import argparse
import base64
import binascii
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time


TOKEN = re.compile(r"[A-Za-z0-9._~+/-]+=*")
DEFAULT_CONFIG = Path.home() / ".workbuddy" / "skills" / "wb-helper" / "config"


def write_credentials(access_token, refresh_token, user_id=None, config_dir=None,
                      *, replace=False):
    """Write the three wb-helper files. Tokens are inputs, never output."""
    for token in (access_token, refresh_token):
        if not isinstance(token, str) or not TOKEN.fullmatch(token):
            raise ValueError("凭证格式不正确")

    try:
        _, payload, _ = access_token.split(".")
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if not isinstance(claims, dict):
            raise ValueError
    except (ValueError, UnicodeError, binascii.Error):
        raise ValueError("无法解析 access token 的账号和有效期") from None

    sub = str(claims.get("sub") or "")
    uid = str(user_id or sub)
    if not TOKEN.fullmatch(uid) or (sub and uid != sub):
        raise ValueError("缺少账号标识，或账号标识与 access token 不匹配")
    exp = claims.get("exp")
    if isinstance(exp, bool) or not isinstance(exp, (int, float)) or not time.time() < exp < 2**53:
        raise ValueError("access token 已过期或没有有效期限")

    directory = Path(config_dir or os.environ.get("WB_CONFIG_DIR") or DEFAULT_CONFIG).expanduser().resolve()
    if any((p / ".git").exists() for p in (directory, *directory.parents)):
        raise ValueError("凭证目录不能位于 Git 工作区")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt" and directory.stat().st_mode & 0o077:
        raise ValueError("配置目录允许其他用户访问；请先将权限收紧为 700")

    values = {"token": access_token, "refresh_token": refresh_token, "user_id": uid}
    targets = {name: directory / name for name in values}
    for path in targets.values():
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("凭证文件路径不是普通文件")
    if not replace and any(path.exists() for path in targets.values()):
        raise FileExistsError("目标已有凭证；确认同账号后才使用 --replace")
    existing_uid = targets["user_id"]
    if replace and existing_uid.exists() and existing_uid.read_text(encoding="utf-8").strip() != uid:
        raise ValueError("拒绝覆盖另一账号的凭证")
    if replace and not existing_uid.exists() and any(path.exists() for path in targets.values()):
        raise ValueError("现有凭证缺少账号标识，无法确认是否可覆盖")

    staged = {}
    try:
        for name, value in values.items():
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="\n", dir=directory,
                prefix=".wb-credential-", delete=False,
            ) as tmp:
                staged[name] = Path(tmp.name)
                tmp.write(value)
                tmp.flush()
                os.fsync(tmp.fileno())
        for name, path in staged.items():
            if replace:
                os.replace(path, targets[name])
            elif os.name == "nt":
                # Windows rename already rejects an existing destination.
                os.rename(path, targets[name])
            else:
                # Publish without silently overwriting a file created after the preflight.
                os.link(path, targets[name])
    finally:
        for path in staged.values():
            path.unlink(missing_ok=True)
    return directory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config-dir", type=Path)
    parser.add_argument("--replace", action="store_true", help="允许覆盖同账号的凭证")
    args = parser.parse_args()
    if sys.stdin.isatty():
        parser.error("请由本机程序通过 stdin 提供 JSON，不要在终端粘贴凭证")
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("输入不是 JSON 对象")
        write_credentials(
            payload.get("access_token"), payload.get("refresh_token"),
            payload.get("user_id"), args.config_dir, replace=args.replace,
        )
    except json.JSONDecodeError:
        print("写入失败：输入不是合法 JSON", file=sys.stderr)
        return 1
    except ValueError as error:
        if type(error) is ValueError:
            print("写入失败：" + str(error), file=sys.stderr)
        else:
            print("写入失败：凭证或配置文件格式不正确", file=sys.stderr)
        return 1
    except OSError as error:
        if type(error) is FileExistsError and error.errno is None:
            print("写入失败：目标已有凭证；确认同账号后才使用 --replace", file=sys.stderr)
        else:
            print("写入失败：检查配置目录和文件权限；如已写入部分文件，请先检查再重试", file=sys.stderr)
        return 1
    print("凭证已写入本机配置（token、refresh_token、user_id）；未显示凭证值。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
