# mytv-epg

小米电视（Android 6，系统字体仅覆盖 拉丁/西里尔/希腊/CJK/假名/韩文）可用的 **世界电视节目单**。

- 数据源：[`fehmi.github.io/world-epg`](https://fehmi.github.io/world-epg/guide.xml.gz)（iptv-org/epg 生成，每日更新）
- 每天 16:45 (CST) 由 GitHub Actions 自动抓取、过滤后发布到 GitHub Pages：<https://wongkit020.github.io/mytv-epg/guide.xml.gz>
- 过滤规则见 [`filter_epg.py`](filter_epg.py)：剔除系统字体无法显示的语种（阿拉伯语、希伯来语、泰语、印地语、泰米尔语、泰卢固语、亚美尼亚语、孟加拉语等），多语种节目保留可正常显示的版本（如英文标题）；去掉 `┊ ⋗ ♪` 等装饰符号；只保留近期与未来节目。

电视端（mytv-android）：设置 → 订阅源与节目单 → 节目单地址 → 添加 XMLTV 节目单链接，填上面的 Pages 地址。
