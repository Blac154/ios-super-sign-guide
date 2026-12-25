#!/usr/bin/env python3
"""OTA 安装清单（manifest.plist）生成器：企业签/内测分发时生成 itms-services 安装链接。

用法：
    python3 ota_manifest.py \
        --ipa-url https://example.com/app.ipa \
        --bundle-id com.example.app \
        --version 1.0.0 \
        --title "My App" \
        --out manifest.plist

生成后把 manifest.plist 放到 HTTPS 服务器上，安装链接为：
    itms-services://?action=download-manifest&url=https://example.com/manifest.plist

注意：IPA 和 manifest 都必须走 HTTPS 且证书有效，否则 iOS 会报「无法安装 App」。
只依赖 Python 标准库。
"""
import argparse
import plistlib
import sys
import urllib.parse


def build_manifest(ipa_url: str, bundle_id: str, version: str, title: str) -> dict:
    return {
        "items": [
            {
                "assets": [{"kind": "software-package", "url": ipa_url}],
                "metadata": {
                    "bundle-identifier": bundle_id,
                    "bundle-version": version,
                    "kind": "software",
                    "title": title,
                },
            }
        ]
    }


def main() -> int:
    p = argparse.ArgumentParser(description="生成 iOS OTA 安装 manifest.plist")
    p.add_argument("--ipa-url", required=True, help="IPA 的 HTTPS 下载地址")
    p.add_argument("--bundle-id", required=True, help="App 的 Bundle ID")
    p.add_argument("--version", required=True, help="版本号，如 1.0.0")
    p.add_argument("--title", required=True, help="安装时显示的 App 名称")
    p.add_argument("--out", default="manifest.plist", help="输出文件（默认 manifest.plist）")
    p.add_argument("--manifest-url", help="manifest 上线后的 HTTPS 地址，给出则打印安装链接")
    args = p.parse_args()

    if not args.ipa_url.startswith("https://"):
        print("警告：IPA 地址不是 HTTPS，iOS 会拒绝安装。", file=sys.stderr)

    manifest = build_manifest(args.ipa_url, args.bundle_id, args.version, args.title)
    with open(args.out, "wb") as f:
        plistlib.dump(manifest, f)
    print(f"已生成 {args.out}")

    if args.manifest_url:
        encoded = urllib.parse.quote(args.manifest_url, safe="")
        print(f"安装链接：itms-services://?action=download-manifest&url={encoded}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
