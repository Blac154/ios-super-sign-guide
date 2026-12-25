#!/usr/bin/env python3
"""IPA 检查工具：不解包到磁盘，直接读 IPA 里的关键信息。

用法：
    python3 ipa_inspector.py your-app.ipa

输出：Bundle ID、版本号、最低系统版本、签名描述文件（mobileprovision）
的名称、到期时间、包含的设备数（超级签按设备分发时可核对 UDID 是否在内）。

只依赖 Python 标准库，macOS / Linux / Windows 均可运行。
"""
import plistlib
import re
import sys
import zipfile
from datetime import datetime, timezone


def find_app_prefix(names):
    for name in names:
        m = re.match(r"(Payload/[^/]+\.app)/Info\.plist$", name)
        if m:
            return m.group(1)
    return None


def parse_mobileprovision(raw: bytes):
    """mobileprovision 是 CMS 签名包裹的 plist，截取 XML 部分解析。"""
    start = raw.find(b"<?xml")
    end = raw.rfind(b"</plist>")
    if start < 0 or end < 0:
        return None
    try:
        return plistlib.loads(raw[start : end + len(b"</plist>")])
    except Exception:
        return None


def inspect(path: str) -> int:
    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        print(f"打不开 IPA：{e}")
        return 1

    names = zf.namelist()
    prefix = find_app_prefix(names)
    if not prefix:
        print("没找到 Payload/*.app/Info.plist，这可能不是标准 IPA。")
        return 1

    info = plistlib.loads(zf.read(f"{prefix}/Info.plist"))
    print("== App 信息 ==")
    print(f"名称        : {info.get('CFBundleDisplayName') or info.get('CFBundleName', '-')}")
    print(f"Bundle ID   : {info.get('CFBundleIdentifier', '-')}")
    print(f"版本        : {info.get('CFBundleShortVersionString', '-')} "
          f"(build {info.get('CFBundleVersion', '-')})")
    print(f"最低系统    : iOS {info.get('MinimumOSVersion', '-')}")

    prov_name = f"{prefix}/embedded.mobileprovision"
    if prov_name not in names:
        print("\n== 签名描述文件 ==")
        print("未找到 embedded.mobileprovision（未签名或签名不完整，装不上先查这里）。")
        return 0

    prov = parse_mobileprovision(zf.read(prov_name))
    if prov is None:
        print("\n描述文件存在但解析失败，可能已损坏。")
        return 0

    print("\n== 签名描述文件 ==")
    print(f"名称        : {prov.get('Name', '-')}")
    print(f"App ID      : {prov.get('Entitlements', {}).get('application-identifier', '-')}")
    expires = prov.get("ExpirationDate")
    if isinstance(expires, datetime):
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        days = (expires - datetime.now(timezone.utc)).days
        state = "已过期，必然掉签" if days < 0 else f"还剩 {days} 天"
        print(f"到期时间    : {expires:%Y-%m-%d}（{state}）")
    devices = prov.get("ProvisionedDevices") or []
    if devices:
        print(f"包含设备    : {len(devices)} 台（超级签/开发签按设备分发，"
              "装不上的设备先核对 UDID 是否在名单里）")
    elif prov.get("ProvisionsAllDevices"):
        print("包含设备    : 企业签（不限设备）")
    else:
        print("包含设备    : 未列设备（App Store / TestFlight 签名）")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(inspect(sys.argv[1]))
