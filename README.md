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
