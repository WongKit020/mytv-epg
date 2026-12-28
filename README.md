# mytv-epg

小米电视（Android 6，系统字体仅覆盖 拉丁/西里尔/希腊/CJK/假名/韩文）可用的 **世界电视节目单**。

- 数据源：[`fehmi.github.io/world-epg`](https://fehmi.github.io/world-epg/guide.xml.gz)（iptv-org/epg 生成，每日更新）
- 每天 16:45 (CST) 由 GitHub Actions 自动抓取、过滤后发布到 GitHub Pages：<https://wongkit020.github.io/mytv-epg/guide.xml.gz>
- 过滤规则见 [`filter_epg.py`](filter_epg.py)：剔除系统字体无法显示的语种（阿拉伯语、希伯来语、泰语、印地语、泰米尔语、泰卢固语、亚美尼亚语、孟加拉语等），多语种节目保留可正常显示的版本（如英文标题）；去掉 `┊ ⋗ ♪` 等装饰符号；只保留近期与未来节目。

电视端（mytv-android）：设置 → 订阅源与节目单 → 节目单地址 → 添加 XMLTV 节目单链接，填上面的 Pages 地址。

## 国内及港澳台频道列表（`cn_hkmo_tw.m3u`）

- **分类（group-title）**：统一按 [iptv-org categories.json](https://github.com/iptv-org/iptv) 官方类别定义取唯一主类（沿用已审定中文名：综合 / 新闻 / 娱乐 / 宗教 / 电影 / 音乐 / 体育 / 少儿 / 文化 / 纪录片 / 教育 / 生活 / 商业 / 美食 / 购物 / 户外 / 家庭 / 旅游 / 天气 / 休闲 / 公共 / 未分类 等）；官方条目缺失或 categories 为空时，按频道定位归入同一枚举（省级卫视/综合频道→综合，专业频道按主题）。
- **地区（App 端按 tvg-id 映射）**：中国七大地理分区（华北 / 东北 / 华东 / 华中 / 华南 / 西南 / 西北）+ 全国（中央级广播电视机构）+ 中国香港 / 中国澳门 / 中国台湾；省级行政区归并依据 GB/T 2260。
- 两套映射的权威表见 App 源码 `ui/v2/V2Taxonomy.kt` 与 `mytv-toolkit/reports/cn_taxonomy_standard.json`。

## 更多订阅源（同站 Pages 托管）

| 文件 | 名称 | 条数 | 说明 |
|---|---|---|---|
| `cn_hkmo_tw.m3u` | 国内及港澳台 | 115 | 央视/卫视/地方台/央视国际 + 港澳台；新增 CGNTV 中文台（中国台湾 · 宗教） |
| `news_public.m3u` | 国际公营新闻 | 14 | 从全球标准版筛出的公营/主流国际新闻：BBC（北美/欧洲）、德国之声（英/俄/西/阿）、美国 ABC News Live 1/3/5、澳大利亚 ABC、CBC、半岛电视台英语、欧洲新闻台（意）、Current Time TV；全部实测可播 |
| `themed.m3u` | 专题频道 | 76 | 从全球标准版派生：体育 20 / 电影 16 / 音乐 13 / 少儿 9 / 剧集 6 / 纪录片 6 / 动画 6，分类沿用官方类别规范 |
| `radio.m3u` | 电台 | 41 | 实测可连接的纯音频流（MP3/AAC/HLS）：新闻 13 / 音乐 9 / 综合 19，覆盖港台/内地/英美；无 EPG。全部为 http 或 Android 6 可信任的 https（Let's Encrypt 新根证书的流已换 http 或剔除） |

地址前缀均为 `https://wongkit020.github.io/mytv-epg/`。在电视端：订阅源 → 添加订阅源 → 填对应 `.m3u` 地址。

### 中文 EPG 对齐

- 所有视频源统一保留 iptv-org 的 `tvg-id`（如 `BBCNews.uk` / `TTVNews.tw` / `CCTV1`），与本仓库过滤后的 `guide.xml.gz`（源自 world-epg，含中文频道）按同一 ID 对齐；`news_public.m3u`、`themed.m3u` 由全球标准版派生，ID 原样继承，无需额外映射。
- 地区由 App 端按 `tvg-id` 国家码推导（ISO 3166-1 → 七大洲）或国内频道逐个登记（GB/T 2260），无需在 M3U 里重复写地区。
- `radio.m3u` 为音频流，iptv-org / world-epg 没有对应节目单，App 内不显示 EPG 属正常。
- 电视端多为 Android 6，系统只信任出厂根证书：新增 / 修改任何 https 流前先核对证书链（`openssl verify -CAfile tv_ca_bundle.pem`），不信任的优先找同台 http 流。

### 自建 / 局域网源

用自己的 M3U 或 EPG 文件当订阅源：把文件放到局域网任意电脑，用 `python -m http.server 8080` 起静态服务，再在电视端添加 `http://<电脑IP>:8080/xxx.m3u`；模板、字段说明与校验命令见 `mytv-toolkit/local-source/README.md`（随工程目录提供）。
