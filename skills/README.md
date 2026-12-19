# 小豆桌宠 · 技能仓库

这里的每一个 `.json` 就是一个可下载的技能模块。App 里的「技能商店」会读 `index.json` 列出所有技能，用户挑着下载。

## 技能文件格式

```json
{
  "id": "movie",
  "name": "电影推荐",
  "icon": "🎬",
  "version": "1.0",
  "category": "内容",
  "desc": "一句话说明这个技能干什么",
  "author": "小豆",
  "triggers": ["电影", "影片", "最近上映"],
  "examples": ["推荐几部好看的电影"],
  "systemPrompt": "可选：这个技能专属的 system 提示词",
  "fallback": "没开 API 时说的话",
  "search": {
    "base": "搜索接口地址",
    "param": "关键词参数名",
    "countParam": "条数参数名",
    "count": 5,
    "fields": "要保留的字段，逗号分隔，空则自动挑常见字段",
    "maxChars": 900
  },
  "steps": [
    {"name": "步骤名", "action": "search", "desc": "这一步做什么"},
    {"name": "总结", "action": "ask", "prompt": "模板", "maxTokens": 300}
  ]
}
```

### action 支持

| action | 作用 |
| --- | --- |
| `current_time` | 读系统时间，写进 `{{time}}` 和 `{{previous}}` |
| `device_info` | 读本机信息（电量/内存/存储/网络/机型/运营商），写进 `{{data}}` |
| `search` | 按 `search` 配置调一次搜索接口，摘要写进 `{{data}}`，同时记录关键词和条数 |
| `ask` | 交给 API 生成（用 `prompt` 模板），没开 API 就用 `fallback` |
| `reply` | 直接返回固定话术（`prompt` 是模板） |
| `open_url` | 打开网页（`arg` 是 url 模板） |
| `nav` | 打开地图导航（`arg` 是地点，空则用关键词） |
| `app_open` | 打开系统设置页（`arg` = wifi/bluetooth/location/...） |
| `clock` | 本地设置系统闹钟 / 倒计时（`arg` 填 `auto` 时从你的话里自动解析时间，闹钟助手和倒计时技能用它） |

### 模板变量

`{{input}}` 用户原话、`{{query}}` 抽出的关键词、`{{time}}` 当前时间、`{{nick}}` 用户昵称、`{{data}}` 上一步的数据、`{{previous}}` 上一步的结果、`{{result}}` 同 `{{previous}}`。

### 执行后会给用户看什么

1. 气泡先冒：「🎬 电影推荐 · 关键词「xxx」· 参考 N 条」
2. 然后说回答
3. 最后追加一段：用了哪个技能、每一步做了什么、搜索关键词、参考结果条数、API 还是本地生成
4. 对话页里回答下面有小标签，点一下弹出完整过程

## 新增技能

1. 在 `skills/` 下加一个 `<id>.json`
2. 在 `index.json` 的 `skills` 数组里加一项（id/name/icon/version/desc/category/url）
3. 用户在 App 里点「刷新」就能看见
