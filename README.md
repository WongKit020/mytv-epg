# mytv-epg

小米电视（Android 6，系统字体仅覆盖 拉丁/西里尔/希腊/CJK/假名/韩文）可用的 **世界电视节目单**。

- 数据源：[`fehmi.github.io/world-epg`](https://fehmi.github.io/world-epg/guide.xml.gz)（iptv-org/epg 生成，每日更新）
- 每天 16:45 (CST) 由 GitHub Actions 自动抓取、过滤后同时发布到 GitHub Pages 与腾讯云 COS：<https://wongkit020.github.io/mytv-epg/guide.xml.gz> / <https://mytv-epg-1369229855.cos.ap-guangzhou.myqcloud.com/guide.xml.gz>（电视端当前用 COS 地址，国内访问稳定）
- 过滤规则见 [`filter_epg.py`](filter_epg.py)：剔除系统字体无法显示的语种（阿拉伯语、希伯来语、泰语、印地语、泰米尔语、泰卢固语、亚美尼亚语、孟加拉语等），多语种节目保留可正常显示的版本（如英文标题）；去掉 `┊ ⋗ ♪` 等装饰符号；只保留近期与未来节目。

电视端（mytv-android）：订阅源 → 添加订阅源填下面的 M3U 地址；节目单地址填上面的 Pages 节目单地址。

## 订阅源（整合为 2 个）

| 文件 | 名称 | 条数 | 说明 |
|---|---|---|---|
| `all_channels.m3u` | 全球及国内港澳台 | 2941 | 视频源总表：全球频道 + 国内及港澳台（含央视/卫视/地方台/央视国际/港澳台），一个源覆盖全部地区与分类，不再需要在多个订阅源之间切换 |
| `radio.m3u` | 电台 | 190 | 纯音频电台（新闻 13 / 音乐 49 / 粤语·华语 13 / 综合 65 / 国际 50），radio-browser 全球候选池实测筛选（MP3/AAC/HLS），台标覆盖 99/190，无 EPG |

地址前缀均为 `https://wongkit020.github.io/mytv-epg/`。GitHub Pages 访问不稳时的备用 CDN 镜像（jsDelivr，随仓库同步，可能有数小时缓存延迟）：`https://cdn.jsdelivr.net/gh/WongKit020/mytv-epg@main/all_channels.m3u`、`https://cdn.jsdelivr.net/gh/WongKit020/mytv-epg@main/radio.m3u`。

旧的多份列表（`cn_hkmo_tw.m3u` 115 条、`news_public.m3u` 14 条、`themed.m3u` 76 条）已并入 `all_channels.m3u` 并从本仓库移除；其内容分别对应：国内及港澳台 → 合并源的对应地区分区，国际公营新闻/专题 → 合并源「新闻」「体育」「电影」等分类下的同一批频道。

## 命名与分类规范

- **分类（group-title）**：统一按 [iptv-org categories.json](https://github.com/iptv-org/iptv) 官方类别定义取唯一主类，使用官方中文规范名（综合 / 新闻 / 娱乐 / 宗教 / 电影 / 音乐 / 体育 / 剧集 / 少儿 / 文化 / 纪录片 / 议会 / 教育 / 喜剧 / 动画 / 生活 / 商业 / 美食 / 购物 / 经典 / 户外 / 家庭 / 汽车 / 旅游 / 科学 / 天气 / 休闲 / 公共 / 未分类），展示顺序按 App 内 `V2_CATEGORY_ORDER`（不按 M3U 分组先后）。官方 categories 为空的频道归「未分类」。
- **频道命名**：有公认中文译名的用中文译名（如 BBC 新闻台、半岛电视台、德国之声），其余保留 iptv-org 官方频道原名；国内频道用官方中文名（CCTV-1 综合、广东卫视、广州电视台）。统一后缀：` (1080p)` 等画质、` [地区限制]`（Geo-blocked）、` [非全天]`（Not 24/7）。同一订阅源内频道名不重复。
- **地区（App 端按 tvg-id 映射，不在 M3U 里写死）**：
  - 国内及港澳台频道：全国（中央级广播电视机构）+ 中国七大地理分区（华北 / 东北 / 华东 / 华中 / 华南 / 西南 / 西北，省级归并依据 GB/T 2260）+ 中国香港 / 中国澳门 / 中国台湾；
  - 其他频道：ISO 3166-1 国家码 → 七大洲（UN M49，俄罗斯归欧洲、塞浦路斯/土耳其/高加索归亚洲、埃及归非洲）；
  - 合并源中两类同处一源：App 端按频道分别归类，地区行先列国内分区、再列七大洲。
- 权威表见 App 源码 `ui/v2/V2Taxonomy.kt`；国内映射另见 `mytv-toolkit/reports/cn_taxonomy_standard.json`。

## 校验与筛选口径

`all_channels.m3u` 由 `mytv-toolkit` 工具箱全量实测生成：

1. 以 iptv-org 最新 index（11136 条）全量跑播检查（Master→媒体列表→首个分片三层，HTTP 200 且拿到媒体数据）；
2. 仅收录 **首包 ≤ 2.0s、首个分片 ≤ 2.5s** 的流；不按频道标签承弃：已停播（closed）标记但流实测可用的条目同样收录，index 中无成人（NSFW）可用流；国内及港澳台（cn/hk/mo/tw）不再单独剔除，统一并入同一份源；
3. https 流按「电视 Android 6 系统根证书 + App 内置 Mozilla 公共根」双重校验证书链；
4. 稳定性复测：全量检查中首次未通过的条目，低并发（8 线程）至少复测 3~6 轮；仅在多数轮次通过且中位首包/分片达标时保留，持续失效或明显慢的剔除（本轮复检剔除 37 条不稳定、持续失效条目，验收后另剔除 2 条持续失效条目）；原标准版中已审定译名的频道优先保留；
5. 新补频道：CCTV+ 1、CCTV-4 中文国际（欧洲）、CGTN Global Biz、湖南政法频道、哈尔滨生活频道、QTV-2、QTV-5、NewsWorld（中国香港）；另有 5 个 CGTN 语种频道官方直连（阿拉伯语/法语/俄语/西班牙语/纪录）、贵州卫视 4K、湖南卫视 4K、TV BRICS 中文，以及 16 个此前按「已停播」标签误剔、实测流畅的境外频道（ADN 40、Circle、Comedy Central Brasil、探索频道（俄罗斯）、探索科学频道（美国）、Dvojka、Future TV、Glas、Gems TV、HBO 3 (Poland)、Mediaset Extra、NTV Style、Skai 电视台、Unknown Russia HD/SD、Utsav Bharat）。
6. **台标可达性（2026-12-31）**：`all_channels.m3u` 台标主机逐主机实测（PC 直连 curl，8s 超时），178 个主机中 58 个不可达（i.imgur.com / i.ibb.co / jiotvimages.cdn.jio.com / raw.giteeusercontent.com / play-lh.googleusercontent.com 等，大陆网络打不开导致 App 卡片无台标）；对不可达台标逐条寻源：iptv-org logos.json（频道 ID 精确匹配，Wikimedia/可达主机优先）→ api.wikimedia.org 维基页面图 → Commons 文件搜索（后两者要求命中文件名含 logo 且与频道名词汇相关，防止错配），每个新 URL 均验证 HTTP 200 + image/* 后写入；最终 165 条替换为 upload.wikimedia.org / thumb.wikimedia.org / dtil.tmsimg.com 等实测可达源，其余 1893 条无可用替代维持原样（不伪造 URL）。报告存 `mytv-toolkit/reports/logo_fix_20261231/`。

## 电台复检与筛选口径（2026-12-30）

`radio.m3u` 采用与电视频道一致的「全球刮削 → 批量验证 → 多轮复测」流程重建：

1. **候选池**：radio-browser 社区电台库（de1/at1/nl1/fi1 多镜像，按 39 个国家/6 种语言/21 个标签/57 个旗舰台名检索），去重后 2521 条；按华语圈全量 + 其余国家按票数/码率取样并入原 41 条，组成 747 条候选池；
2. **批量验证**：HLS 走 Master→媒体→分片三层链路探测，Icecast/直链 mp3/aac/revma 走 HTTP 持续收流探测（6 秒 ≥40KB）；首轮 747 条中 524 条通过；
3. **多轮复测**：通过者再独立复测 2 轮（间隔重连），仅保留三轮全部通过者（原 41 条不豁免、同池竞争，39 条通过）；
4. **终版 190 条**：华语 120 条 + 国际 70 条（每国 ≤3、按票数/码率择优），同台多流取最佳；tvg-id 使用 radio-browser stationuuid（100% 覆盖），分组按实际类型规范化（新闻/音乐/粤语·华语/综合/国际）；
5. **台标**：radio-browser favicon 逐一验证（HTTP 200 + 图片格式）后写入，覆盖 99/190；无可用台标的电台留空并记录于 `mytv-toolkit/reports/radio_20261230/`（不伪造 URL）。

报告与脚本存档：`mytv-toolkit/reports/radio_20261230/`（candidates_raw / screen_r1 / retest_r2 / retest_r3 / retest_verdict / radio_final_selection / radio_final_check）。

## 中文 EPG 对齐

- 所有视频源统一使用 iptv-org / world-epg 的 `tvg-id`（如 `BBCNews.uk@HD` / `CCTV1.cn@SD` / `HunanTV.cn@SD` / `RTHKTV31.hk@SD`），与本仓库过滤后的 `guide.xml.gz` 按同一 ID 对齐。原本地代理国内台/港澳台（旧 ID `CCTV1`、`湖南卫视`、`RTHK31.hk` 等）已批量改为节目单 ID（38 条）；台上同名多线路（如 湖南卫视 与 湖南卫视 4K、CGTN 法语 与 CGTN 法语直连）共用同一 `tvg-id`，共用同一节目单。
- `channels.m3u` 是 EPG 白名单（与 `all_channels.m3u` 同步维护，只取其中的 tvg-id），工作流每次发布都会按最新白名单重滤节目单，保证新频道不漏节目单。
- 地区由 App 端按 `tvg-id` 国家码/国内归属表推导，无需在 M3U 里重复写地区。
- `radio.m3u` 为音频流，iptv-org / world-epg 没有对应节目单，App 内不显示 EPG 属正常。

## 更多订阅源

### 自建 / 局域网源

用自己的 M3U 或 EPG 文件当订阅源：把文件放到局域网任意电脑，用 `python -m http.server 8080` 起静态服务，再在电视端添加 `http://<电脑IP>:8080/xxx.m3u`；模板、字段说明与校验命令见 `mytv-toolkit/local-source/README.md`（随工程目录提供）。

### 注意

- 电视端多为 Android 6：新增/修改 https 流时需确认证书链可被电视信任（系统根或 App 内置 Mozilla 公共根）；不信任的优先找同台 http 流。
- 流地址随时可能失效；发现个别频道打不开属源端波动，可在 App 内手动重新加载订阅源或换次选源。
