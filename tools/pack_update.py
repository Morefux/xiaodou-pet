#!/usr/bin/env python3
"""把 APK 切成 base64 分段并生成 update/latest.json。

用法：
    python3 tools/pack_update.py <apk路径> <versionCode> <versionName> "更新说明"

例：
    python3 tools/pack_update.py XiaodouPet-2.2.apk 4 2.2 "修了几个小问题"

生成的 update/apk/v<版本>.partNN.b64 与 update/latest.json 一起提交即可。
App 端会逐段下载、Base64 解码、拼成 APK 后调系统安装器。
"""

import base64
import json
import os
import sys

PART_BYTES = 120 * 1024  # 每段原始字节数（base64 后约 160 KB，单文件不会过大）


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        return 1
    apk, code, name, notes = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "update", "apk")
    os.makedirs(out_dir, exist_ok=True)

    with open(apk, "rb") as f:
        raw = f.read()

    # 先清掉同一版本的旧分段，避免残留
    for fn in os.listdir(out_dir):
        if fn.startswith("v%s." % name):
            os.remove(os.path.join(out_dir, fn))

    parts = []
    for i in range(0, len(raw), PART_BYTES):
        chunk = raw[i:i + PART_BYTES]
        rel = "update/apk/v%s.part%02d.b64" % (name, i // PART_BYTES + 1)
        with open(os.path.join(root, rel), "w", encoding="ascii") as f:
            f.write(base64.b64encode(chunk).decode("ascii"))
        parts.append(rel)

    manifest = {
        "versionCode": code,
        "versionName": name,
        "publishedAt": "",
        "minSdk": 24,
        "notes": notes,
        "apkUrl": "",
        "parts": parts,
    }
    with open(os.path.join(root, "update", "latest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("APK %.1f KB -> %d 段，已写入 update/latest.json" % (len(raw) / 1024.0, len(parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
