<div align="center">

<img src=".github/assets/qinbridge.png" alt="琴桥 QinBridge" width="104">

# 琴桥在线曲库

**QinBridge Scores** · 下载、分享，让喜欢的旋律在琴桥中响起。

<a href="https://github.com/DZXH-TX/QinBridge-Scores/actions/workflows/score-check.yml"><img src="https://github.com/DZXH-TX/QinBridge-Scores/actions/workflows/score-check.yml/badge.svg?branch=main" alt="乐谱校验状态"></a>

`.qinscore` · UTF-8 JSON · 中文 / English

[多游戏](scores/General) · [原神](scores/genshin) · [星布谷地](scores/petit-planet) · [合奏曲库](ensembles) · [贡献指南](CONTRIBUTING.md) · [格式说明](docs/SCORE-FORMAT.md) · [许可说明](LICENSE.md)

</div>

---

琴桥的独立乐谱仓库。每份曲谱保存曲名、适用游戏、谱面与演奏设置。文字谱和 MIDI 谱分别使用 `"releases": "text"` 和 `"releases": "midi"`。更新曲库无需重新安装软件；下载到本地后，也可以离线使用。

## 多人合奏

在琴桥「合奏演奏」中，由主机选游戏和曲目，各端按同一份编排下载自己的演奏素材。第一次尝试可以选双人 MIDI《雨檐与远钟》。三人 JSON《三盏灯的河岸》演示各声部错开进场、独立变速和中途换乐器。

[合奏曲目索引](ensembles/catalog.json) · [分段编排与投稿说明](docs/ENSEMBLES.md)

## 参与琴桥

| 🎼 提交乐谱 · Pull Request | 💬 问题反馈 · Issues |
| --- | --- |
| 分享新乐谱，或提交已有乐谱的修订。 | 反馈软件故障、功能建议、使用疑问或乐谱问题。 |
| 随 PR 提交乐谱、目录，也可附上来源与署名说明。 | 选择反馈类型，补充现象、步骤或你的想法。 |
| **[提交乐谱 PR →](https://github.com/DZXH-TX/QinBridge-Scores/compare)** | **[创建反馈 Issue →](https://github.com/DZXH-TX/QinBridge-Scores/issues/new/choose)** |

第一次贡献乐谱？从 **[贡献指南](CONTRIBUTING.md)** 开始，跟着示例完成 Fork、添加文件、生成目录和提交 PR。

## 获取乐谱

**在琴桥中下载**：打开「在线曲库」→ 刷新目录 → 选择曲目 → 下载到本地曲库。

**从仓库下载**：选择下面的入口，打开 `.qinscore` 文件后点击 **Download raw file**，再到琴桥的「曲谱文件」页面导入。

文字谱可通过 `playbackControl` 接管播放设置。按小节变速支持渐慢、渐快与保持速度，见[变速示例](examples/text/tempo-map.qinscore)。新版安卓和 PC 客户端按内容读取过去的 v1、v2、v3 曲谱。

| 按游戏查找 | 完整目录 | 整库下载 |
| --- | --- | --- |
| [浏览各游戏曲谱](scores) | [曲目索引](catalog.json) | [下载仓库 ZIP](https://github.com/DZXH-TX/QinBridge-Scores/archive/refs/heads/main.zip) |

ZIP 解压后的乐谱位于 `scores/` 中。已下载的乐谱保留在本地，刷新在线目录不会覆盖你的本地编辑。

<details>
<summary>Download instructions in English</summary>

Open [scores](scores) and choose a game. [General](scores/General) contains scores for multiple games. The `language` field identifies English (`en-US`) and Chinese (`zh-CN`) versions. Download the raw `.qinscore` file and import it into QinBridge.

Submit scores through **Pull Requests**. Report bugs, suggestions, or questions through **Issues**.

</details>

## 中国大陆备用下载源

GitHub 是主下载源。中文镜像的自定义域名尚未开放，目前请使用 GitHub 下载。单人曲库按 `language` 筛选中文曲谱，沿用 GitHub 的游戏目录和文件名，另生成一份中文索引。合奏曲库使用独立的 `ensembles/` 目录，镜像保留原始文件内容和文件名。

镜像开启防盗链。琴桥从自定义域名下载文件，后台同步工作流通过存储桶的 HTTPS 地址独立校验。两者在请求单人目录、合奏目录和曲谱时均发送 `Referer: https://objectstorage-download.dzxh-tx.cn/`。浏览器直接打开文件链接或旧版客户端未发送该请求头时，镜像会返回 HTTP 403。

工作流 [Sync mainland score mirror](https://github.com/DZXH-TX/QinBridge-Scores/actions/workflows/sync-mainland-mirror.yml) 在 `main` 更新曲谱、同步工具或自动合并曲谱后运行，也提供 `Run workflow` 手动入口。每次从最新 `main` 生成中文目录，经公开 HTTPS 连接逐份比对目录和曲谱。最多并发下载 16 份，遇到暂时性网络错误会重试两次。

内容一致时跳过上传。发现缺失或内容不同的文件时，先上传有变化的曲谱，再发布有变化的目录，最后重新核对全部公开文件。移出目录的歌曲不再列出，同步过程不会删除远端文件。同一时间只执行一个同步任务，单次限时 60 分钟。

维护者在仓库的 Actions Secrets 中配置此镜像桶的 `RAINYUN_MIRROR_ACCESS_KEY_ID` 与 `RAINYUN_MIRROR_SECRET_ACCESS_KEY`。密钥仅在上传步骤使用。镜像下载地址为 `https://objectstorage-download.dzxh-tx.cn/`，仅上传时使用的 S3 端点为 `https://cn-nb1.rains3.com`。

## 写出第一份乐谱

推荐先在琴桥中编辑、试听并导出，再提交到仓库。

| 文档 / 示例 | 你能找到什么 |
| --- | --- |
| [贡献指南](CONTRIBUTING.md) | 文件放在哪里、如何更新目录、怎样发起 PR |
| [格式说明](docs/SCORE-FORMAT.md) | 完整 JSON 示例、数字谱与键盘谱、节奏参数 |
| [数字谱示例](examples/text/numbers.qinscore) | 可导入的入门练习，包含单音、和弦、琶音与休止 |
| [键盘谱示例](examples/text/keyboard.qinscore) | 同一练习的键盘记谱版本 |
| [文件控制示例](examples/text/file-controlled.qinscore) | 自编短音阶，演示如何接管部分播放参数 |
| [MIDI 示例](examples/midi/midi.qinscore) | 保留原始音符、音轨及速度的单音曲谱 |

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `scores/<游戏标识>/` | 单游戏曲谱与同名来源说明 |
| `scores/General/` | 支持多款游戏的曲谱与同名来源说明 |
| `catalog.json` | 客户端使用的曲目索引，由曲谱文件生成 |
| `examples/text/` 和 `examples/midi/` | 格式示例，供下载练习 |
| `docs/` 和 `authorizations/` | 格式说明、溯源记录及授权凭证 |
| `tools/` 和 `.github/workflows/` | 校验、索引生成和镜像同步 |

客户端读取 `game` 和 `language` 筛选曲谱，再使用目录的 `file` 路径下载。星布谷地的 23 份七音谱可从在线曲库获取，下载后可离线使用。详见[游戏标识和示例](docs/SCORE-FORMAT.md#适用游戏)。

## 问题与建议

此仓库的 Issues 同时接收 **琴桥软件** 与 **在线曲库** 的反馈。提交前可先[搜索已有反馈](https://github.com/DZXH-TX/QinBridge-Scores/issues)，相同问题可以补充到现有讨论中。

| 反馈内容 | 入口 |
| --- | --- |
| 软件报错、无法导入、下载失败、演奏异常，或某份乐谱有误 | [报告问题](https://github.com/DZXH-TX/QinBridge-Scores/issues/new?template=01-bug-report.yml) |
| 新功能、操作体验、界面或曲库改进建议 | [提出建议](https://github.com/DZXH-TX/QinBridge-Scores/issues/new?template=02-feature-request.yml) |
| 不清楚某项设置、格式规则或贡献步骤 | [使用咨询](https://github.com/DZXH-TX/QinBridge-Scores/issues/new?template=03-question.yml) |

报告故障时，请尽量提供琴桥版本、Windows 版本、复现步骤和相关截图；乐谱问题请附上文件名或链接。

## 校验与合并

[格式与示例](docs/SCORE-FORMAT.md)说明了文字谱、MIDI、可选播放控制与兼容规则。目录同时提供适用游戏列表。

提交 PR 后，GitHub Actions 会并行检查 JSON 格式、曲谱类型、`playbackControl`、谱面、参数范围和目录一致性。**仅修改乐谱、目录及可选随谱来源说明，通过检查且满足分支保护规则的非草稿 PR，会由机器人批准并合并。**

工作流、校验器和文档变更由维护者审核。具体流程见[贡献指南](CONTRIBUTING.md#checks)。

## 许可与来源

| 对象 | 使用规则 |
| --- | --- |
| 仓库工具与 CI 代码 / 配置 | [标准 MIT](LICENSES/MIT.txt) |
| 本项目原创文档与示例 | [标准 CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) |
| 正式乐谱 | 按各曲目的实际授权 |
| 琴桥软件本体 | [闭源专有软件，仅通过微软商店分发](SOFTWARE-LICENSE.md) |

开发者/发布者：**DZXH CR Tech**<br>
GitHub 账号：**DZXH-TX**<br>
说明：DZXH-TX 与 DZXH CR Tech 为同一开发者的 GitHub 账号与微软商店开发者身份。两份标准许可的适用范围见[许可说明](LICENSE.md)。

曲目出处与谱面对照见[乐谱溯源表](docs/SCORE-PROVENANCE.md)。

---

[曲库目录](catalog.json) · [隐私说明](PRIVACY.md) · [许可说明](LICENSE.md) · [软件条款](SOFTWARE-LICENSE.md) · [查看 Pull Requests](https://github.com/DZXH-TX/QinBridge-Scores/pulls)
