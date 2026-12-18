# 小豆桌宠 · Xiaodou Pet

一只住在安卓手机屏幕上的小伙伴。纯原生 Java 手写，**不依赖 Gradle / AndroidX / 任何第三方库**，最低支持 **Android 7.0（API 24）**，安装包不到 1 MB。

- 版本：**2.1**（versionCode 3）
- 包名：`com.xiaodou.pet`
- 安装包：`XiaodouPet-2.1.apk`（约 920 KB）

---

## 它能做什么

| 模块 | 说明 |
| --- | --- |
| 悬浮桌宠 | 前台服务 + 悬浮窗，可拖动、记住位置、四档大小（104/128/152/188 dp），点一下有反应，长按出菜单，双击回设置 |
| 形象系统 | 内置「小豆」（Canvas 实时绘制）+ 7 个拟人形象（DeepSeek / ChatGPT / Claude / Gemini / Grok / 千问 / Kimi月之暗面），DeepSeek、Claude、Gemini 支持原版 / Q 版切换 |
| 无障碍读屏 | `AccessibilityService` 读取当前窗口文字与点击事件，用于「看看我屏幕」答疑；不截图、不联网 |
| AI 对话（可选） | 勾选后弹窗填「模型接口」+「API Key」，走 OpenAI 兼容的 `/chat/completions`，默认 `https://api.deepseek.com/v1` + `deepseek-flash`；Key 只存本机 |
| 自动更新 | 打开 App 自动查 GitHub 的 `update/latest.json`，有新版本弹窗展示更新内容，点「立即更新」下载安装，按钮实时显示进度 |

---

## 更新机制（本仓库的核心用途）

App 不依赖任何应用商店，直接把这个仓库当更新源。启动时依次尝试：

1. `https://raw.githubusercontent.com/Morefux/xiaodou-pet/main/update/latest.json`（主源，格式见下）
2. `https://api.github.com/repos/Morefux/xiaodou-pet/releases/latest`（备用，需自己建 Release 并挂 `.apk` 附件）
3. 都失败 → 只在「更新内容」里退回本地 `assets/changelog.md`

`update/latest.json` 格式：

```json
{
  "versionCode": 4,
  "versionName": "2.2",
  "publishedAt": "2026-12-20",
  "notes": "这次改了什么，会原样显示在更新弹窗里",
  "apkUrl": "https://example.com/xiaodou-2.2.apk",
  "parts": ["update/apk/v2.2.part01.b64", "update/apk/v2.2.part02.b64"]
}
```

- `apkUrl`：APK 直链，填了就走它（`parts` 会被忽略）。
- `parts`：APK 切成若干段 **base64 文本**放在仓库里，App 逐段下载、解码、拼成一个 APK。适合没有文件托管环境、只用 GitHub 的情况。
- 两者都留空 → App 的更新按钮变成「去下载页」，跳转 Releases 页面。
- 判断是否需要更新：`versionCode` 大于本机就提示；`versionCode` 为 0 时按 `versionName` 比较。

`update/changelog.md` 是「设置 → 更新内容」优先读取的文件，格式随意，建议按版本倒序写。

### 发一个 2.2 版本

```bash
python3 tools/pack_update.py XiaodouPet-2.2.apk 4 2.2 "本次更新说明"
```

脚本会把 APK 切成 base64 分段写进 `update/apk/`，同时生成带 `parts` 的 `update/latest.json`。把 `update/` 目录提交上去，已安装旧版的手机下次打开就能收到更新。

---

## 构建

不需要 Gradle，`pet-app/build.sh` 就是完整流水线：`aapt2 compile → aapt2 link → javac → d8 → zipalign → apksigner`。

```bash
export JAVA_HOME=/path/to/jdk17
export ANDROID_SDK_ROOT=/path/to/android-sdk     # 需要 platforms;android-33 与 build-tools;34.0.0
bash pet-app/build.sh
```

关键参数：`--min-sdk-version 24 --target-sdk-version 33`、`javac -source 8 -target 8`、`d8 --min-api 24`。

签名用自签名证书，因此不同签名的版本之间不能覆盖安装 —— 这也是更新功能要求版本必须用同一把 key 签名的原因。

---

## 目录结构

```
pet-app/
  AndroidManifest.xml
  build.sh                  # 免 Gradle 构建脚本
  assets/skins/*.webp       # 10 张透明底形象（7 原版 + 3 Q 版）
  assets/changelog.md       # 本地兜底更新记录
  java/com/xiaodou/pet/
    PetService.java         # 前台服务 + 悬浮窗
    PetView.java            # Canvas 绘制的小豆
    SkinView.java           # 图片形象渲染
    PetBody.java            # 两种形象共用的接口
    Skins.java              # 形象清单
    SkinActivity.java       # 形象选择页
    MainActivity.java       # 设置页（含 AI 弹窗、更新卡片）
    ChatActivity.java       # 对话页
    AiClient.java           # OpenAI 兼容客户端
    Update.java             # 版本检查 / 下载 / 安装
    UpdateDialog.java       # 检查更新与更新内容弹窗
    UpdateProvider.java     # 把 apk 以 content:// 交给系统安装器
    Prefs.java / Lines.java / Ui.java / BootReceiver.java
    PetAccessibilityService.java
update/
  latest.json               # 更新清单（App 读这个）
  changelog.md              # 远程更新记录
  apk/*.b64                 # 更新用的 APK 分段（打包脚本生成）
tools/pack_update.py        # 打包更新分段 + 生成清单
```

> 仓库当前只放了文档、更新清单和脚本；源码与安装包在本地工程里，需要时用网页「Add file → Upload files」拖上去即可（本自动化接口只能写文本文件）。
>
> 形象素材来自网络公开的大模型拟人二创，作者标注 **CC BY-NC-SA 4.0（署名-非商业-相同方式共享）**，请勿商用。
