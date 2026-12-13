# 贡献乐谱

[返回首页](README.md) · [格式说明](docs/SCORE-FORMAT.md) · [许可说明](LICENSE.md) · [查看 PR](https://github.com/DZXH-TX/QinBridge-Scores/pulls)

欢迎分享新乐谱，也欢迎修正错音、节奏和标题。**乐谱文件通过 Pull Request 提交；问题、建议和使用咨询通过 [Issues](https://github.com/DZXH-TX/QinBridge-Scores/issues/new/choose) 反馈。**

## 1. 准备一份可用的乐谱

新版客户端导出的 MIDI 曲谱使用 `"releases": "midi"` 和 `midi`，包含音符、音轨选择、移调、速度和拍号数据。参见 [MIDI 曲谱格式](docs/SCORE-FORMAT.md#midi)。

在琴桥中编辑曲目并试听，保存谱面与节奏设置，然后在「曲谱文件」页面导出 `.qinscore`。文字谱使用 `"releases": "text"`，可额外包含 `playbackControl`。

文件需要保留标题、谱面和演奏设置；使用文件控制时，还要保留顶层 `playbackControl` 和有效的 `settings` 基线。如果手工编写，可以参考[数字谱示例](examples/text/numbers.qinscore)、[键盘谱示例](examples/text/keyboard.qinscore)、[文件控制示例](examples/text/file-controlled.qinscore)和[字段说明](docs/SCORE-FORMAT.md)。

- 每个文件保存一首乐谱，使用 UTF-8 JSON。
- 有来源网页时，将 HTTP(S) 链接填入 `sourceUrl`；没有链接时保留空字符串。
- 每份新增或修订的乐谱都要填写 `releases`、`language` 和 `game`。单游戏示例为 `"game": "yuanshen"`，多游戏示例为 `"game": ["genshin", "sky"]`。参见[游戏标识和别名](docs/SCORE-FORMAT.md#适用游戏)。
- 在 PR 说明中写明作者、来源、适用乐器和分发授权。也可添加独立的来源说明文件。
- 一种语言的版本即可提交，不要求同时提供中英文。

请提交有权公开分享的乐谱并保留原作者的署名和使用条件。详见[许可说明](LICENSE.md)。

### 文件控制播放参数（可选）

文字谱可以用顶层 `playbackControl` 声明要接管的播放参数。播放、预览和摘要都按“文件 `playbackControl` 覆盖值 > 当前可编辑设置（初值为 `settings`）”取值；只有出现的字段会被接管和锁定，未出现的字段仍可编辑。拍号分子 `beatsPerBar` 与分母 `beatUnit` 可分别控制。节奏被接管时界面文字显示“由脚本控制”，但底层仍按 `timing` 枚举计时。

- 普通文字谱省略 `playbackControl`。
- `playbackControl` 出现时须包含至少一个字段。
- 已提供字段不能为 `null`；未知字段、重复键、数值字符串、非有限数、把布尔当数值、错误枚举都会导致检查失败。
- `settings` 仍是必须有效的基线；合并后的每格时长 `60000 / bpm / unitsPerBeat` 必须在 20–2000 毫秒内。

完整示例见[文件控制示例](examples/text/file-controlled.qinscore)。请保留谱面需要的控制字段。

按小节变速时，在 `playbackControl.tempoMap` 中按顺序填写 `atBar`、`bpm` 和可选 `curveToNext`。首点为第 1 小节，`hold` 保持速度，`linearBpm` 渐变到下一点；最后一点保持。不能同时填写 `playbackControl.bpm`，不能超过谱面结尾。参见[变速示例](examples/text/tempo-map.qinscore)与[格式说明](docs/SCORE-FORMAT.md#playback-control)。先在支持的客户端试听，再提交正式曲谱。

## 2. Fork 仓库并创建分支

在本仓库页面点击 **Fork**，创建到你的 GitHub 账户。使用 Git 和 Python 3.10 或更新版本，在本地克隆自己的 Fork；校验工具只使用 Python 标准库，无需额外安装依赖。

将下面的 `YOUR_NAME` 替换为你的 GitHub 用户名：

```console
git clone https://github.com/YOUR_NAME/QinBridge-Scores.git
cd QinBridge-Scores
git switch -c scores/add-my-song
```

已有 Fork 时，先与本仓库的 `main` 同步，再创建本次提交的分支。

## 3. 按游戏放置曲谱

```text
scores/
├── General/
│   ├── 多游戏曲谱.qinscore
│   └── 多游戏曲谱.qinscore.source.json
├── genshin/
│   └── 原神独奏.qinscore
└── petit-planet/
    └── 笛子曲谱.qinscore
```

| 曲谱适用范围 | 存放位置 |
| --- | --- |
| 仅一款游戏 | `scores/<游戏标识>/`，例如 `scores/petit-planet/` |
| 两款或更多游戏 | `scores/General/` |

按[标识表](docs/SCORE-FORMAT.md#适用游戏)选择目录。别名会合并为一个游戏。语言写在曲谱顶层，中文用 `"language": "zh-CN"`，英文用 `"language": "en-US"`。同目录的不同语言版本须用不同文件名。文件名不能以点开头，也不能包含 `\ : * ? " < > |`。曲谱直接放在对应目录下。

修订已有曲目时，直接编辑原文件。若要更换文件名，应移除旧文件，并在下一步重新生成目录。

### 可选：随谱提交来源与署名

可以在同一目录创建 `原文件名.qinscore.source.json`，记录来源链接、原帖标题、作者、补充署名或修改说明。所有字段均为可选；`license` 可以省略，也可以填写其他许可或原作者的实际声明。详见[随谱来源说明格式](docs/SCORE-FORMAT.md#source-notes)。

说明文件不能独立于对应乐谱存在；重命名或删除乐谱时，请一并处理它。说明文件不加入 `catalog.json`，客户端不会读取它。

## 4. 生成目录并提交

在仓库根目录运行：

```console
python -I tools/build_catalog.py
git diff --stat
git add scores catalog.json
git commit -m "Add a score"
python -I tools/validate_scores.py --workers 4
```

`build_catalog.py` 会检查工作区的乐谱并生成 `catalog.json`，目录中的 ID、标题、路径、语言和游戏标识由脚本填写，不需要手工编辑。

提交前请同步最新的 `main`。旧谱投稿时补齐游戏标识、语言和曲谱类型。

**最后一条命令验证的是刚刚创建的 Git 提交。** 所以要先 `git commit`，再运行它；只修改文件而未提交时，它仍会读取旧版本。

如果校验失败，按提示修正乐谱，重新生成目录并提交，再次运行校验。看到类似下面的结果且命令成功退出，就可以推送：

```json
{"scores": 29, "source_notes": 1, "bytes": 102400, "data_only": false}
```

这里的数量与字节数只是示意。未指定 `--base` 时，`data_only` 为 `false` 是正常的，不代表校验失败；GitHub 会在 PR 中比较变更范围。

## 5. 发起 Pull Request

```console
git push -u origin scores/add-my-song
```

回到你的 Fork，点击 **Contribute → Open pull request**。也可以从本仓库的 [New pull request](https://github.com/DZXH-TX/QinBridge-Scores/compare) 进入，选择 **compare across forks**。

- **base repository**：`DZXH-TX/QinBridge-Scores`
- **base**：`main`
- **head repository**：你的 Fork
- **compare**：`scores/add-my-song`

PR 标题可以写“新增《曲名》中文乐谱”或“修正《曲名》的节奏”。说明中写清楚：

1. 新增或修订了哪些曲目。
2. 作者、来源链接与分发授权情况。
3. 是否已在琴桥中导入、试听，以及适用的游戏 / 乐器。
4. 如使用 `playbackControl`，说明接管了哪些字段、为什么，并确认导出文件完整保留了这些字段。
5. 修订已有乐谱时，具体改了什么。

贡献乐谱时，提交相应 `.qinscore`、更新后的 `catalog.json`，以及需要补充的 `.qinscore.source.json`。来源说明可单独在后续 PR 中补充。准备好后，将草稿 PR 标记为 **Ready for review**。

<a id="checks"></a>

## 校验与合并规则

```text
发起 PR → 检查曲谱与目录 → 独立复核当前提交 → 自动批准 → 合并
```

自动流程最多使用 4 个进程并行解析曲谱。只有同时满足以下条件时，PR 才会自动批准、合并：

- 变更仅涉及 `catalog.json`、游戏目录和 `General` 中的 `.qinscore` 及对应的 `.qinscore.source.json`，合计不超过 200 个文件。
- 完整目录与全部曲谱一致，JSON、游戏、类型、`playbackControl`、谱面和参数校验通过；来源说明通过数据格式、路径关联及资源限制检查。
- `playbackControl` 仅适用于文字谱。使用控制字段时，合并后的每格时长须为 20–2000 毫秒。
- PR 不是草稿，分支已更新至最新 `main`。
- 没有待处理的“请求更改”，并满足必需检查、审批和会话解决等分支保护规则。

工作流、工具、文档等变更由维护者审核。基础设施 PR 由维护者合并。GitHub 要求首次贡献者授权运行 Actions 时，需要等待维护者批准运行。

PR 有新提交后会重新检查，旧批准失效。主分支更新后，请同步最新 `main` 到你的分支，解决冲突、重新生成目录并提交；已修复的审查意见仍需要标记为解决。如果条件满足后合并任务仍未继续，可在 Actions 中重新运行相关检查，或请维护者处理。

### 常见校验失败

| 提示 / 现象 | 处理方式 |
| --- | --- |
| `New or updated scores require releases and game` | 补齐曲谱类型和适用游戏 |
| `Invalid or missing score language` | 在曲谱中填写 `language` |
| `Score directory does not match game` | 单游戏选择对应标识目录，多游戏选择 `General` |
| `Unknown game` | 按[标识表](docs/SCORE-FORMAT.md#适用游戏)检查每个游戏名称 |
| `Unknown JSON fields` | 删除未定义字段；署名等信息写在 PR 或 `.qinscore.source.json` 中。曲谱字段以格式说明为准 |
| `releases must match the score content` | 文字谱使用 `text`，包含 `midi` 音符数据的曲谱使用 `midi` |
| `playbackControl must be a nonempty object` / `File control must contain non-null parameters` | 确认 `playbackControl` 至少有一个字段、没有 `null`；再按提示检查类型、范围和合并后的每格时长 |
| `Duplicate JSON key` | 同一个对象中不能重复填写同名字段 |
| `Catalogue must exactly match` | 重新运行 `build_catalog.py`，将曲谱与目录一起提交 |
| `Invalid keyboard note` / `Invalid numeric note` | 检查记谱方式与 `settings.score.notation` 是否一致 |
| `Duplicate simultaneous note` | 同一时刻的和弦不能重复触发同一个音符 |
| 数值、文件大小或分组深度超限 | 对照[格式说明与限制](docs/SCORE-FORMAT.md#limits)调整 |
| `PR must be updated with main` | 合并最新 `main`，重新生成目录并提交 |
| `Source note must accompany an existing score` | 确认说明文件名等于对应乐谱的完整文件名加 `.source.json`；删除乐谱时一并删除说明 |

<details>
<summary>维护者：校验实现与仓库设置</summary>

`Score checks` 使用只读权限。独立的 `workflow_run` 流程从主分支加载校验器，重新验证当前 PR 的固定提交。候选文件只从 Git blob 读取，不检出或执行 PR 中的脚本，也不读取上游工作流的产物或缓存。批准任务只接收固定 SHA 和校验结论，并在提交审批和合并时再次核对 PR。

客户端从目录获取曲谱路径和适用游戏。工具、工作流、示例和文档由维护者审核。

`main` 要求 `qinbridge/score-security` 检查、一份批准及适用的 CODEOWNERS 审核；开启旧批准失效、分支保持最新和会话解决要求，禁止强推和删除。维护者保留管理员手动处理权限。

仓库允许 GitHub Actions 批准 PR，默认工作流权限保持只读。仓库的“允许自动合并”开关开放 GitHub 原生功能；当前自动流程通过 API 直接合并，无需再为每个 PR 手动启用原生自动合并。

修改校验器时运行回归测试：

```console
python -I -m unittest discover -s tools/tests -v
```

新增格式用例后，请同步维护客户端和仓库的测试。

参考：[GitHub workflow_run 文档](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run) · [GitHub Actions 安全指南](https://docs.github.com/en/actions/reference/security/secure-use)。

</details>
