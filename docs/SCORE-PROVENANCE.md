# 现有乐谱溯源记录

[返回首页](../README.md) · [许可说明](../LICENSE.md) · [贡献指南](../CONTRIBUTING.md)

核查日期：2026-10-08（Asia/Shanghai）。核查基线：[40cd031](https://github.com/DZXH-TX/QinBridge-Scores/tree/40cd031d2817051bf3e4bc1fa3f8db87c8fc7a0e)。

## 结果

现有 **28 份文件是 14 份谱面的中英文版本**：每对文件的谱文与演奏设置逐项完全相同。与维护者最初提供的 28 份导出文件比较，谱文和设置也全部一致；14 份英文文件的内部标题按其英文文件名调整。

已定位其中 **12 首、对应 24 份文件**的相同或明确衍生版本公开谱源。另有 **《美人鱼》《鸳鸯戏》两首、对应 4 份文件**的导入链接由维护者明确提供；已核实页面发布者，其中《鸳鸯戏》还有开头三行佐证，但尚未完成这两首的全文对照。

本轮为全部 28 份文件补充 `sourceUrl` 和可选 `.qinscore.source.json`，并区分“公开版本全文对应”与“维护者确认导入来源、待全文核对”。谱面、BPM、节奏和触发设置均保持原样。说明文件记录出处与署名。

## 比对方法

- 比较完整键盘谱，保留音符、大小写、圆括号、方括号、斜杠和段落顺序；比较时去除空白及非谱文标题。
- “去空白全等”指符号序列相同。空格在部分计时模式中决定音符位置。
- 对明确存在反复指示或括号修补的曲目，单独记录差异。没有按歌名、原唱或相近旋律判断为同一份谱。
- 使用作者原帖、视频简介、作者本人置顶评论及回复；《生命线》的全文对照还使用维护时留存的原帖快照。

## 逐曲索引

| 仓库乐谱（中文 / 英文） | 谱面 / 视频发布者 | 来源 | 比较结果 |
| --- | --- | --- | --- |
| [奥黛塔堆雪人 · 沃](../scores/genshin/%E5%A5%A5%E9%BB%9B%E5%A1%94%E5%A0%86%E9%9B%AA%E4%BA%BA%20%C2%B7%20%E6%B2%83.qinscore) / [EN](../scores/genshin/Odette%20Builds%20a%20Snowman%20%C2%B7%20Wo.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/video/BV11Rhs6hESo/) | 作者置顶评论 18 行；去空白后 166 字符全等 |
| [寄明月](../scores/General/%E5%AF%84%E6%98%8E%E6%9C%88.qinscore) / [EN](../scores/General/To%20the%20Bright%20Moon.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/opus/846763505499504663) | 113 行；去空白后 2742 字符全等 |
| [歌唱祖国](../scores/General/%E6%AD%8C%E5%94%B1%E7%A5%96%E5%9B%BD.qinscore) / [EN](../scores/General/Ode%20to%20the%20Motherland.qinscore) | 是星璃啦 | [原始发布页](https://www.bilibili.com/opus/1033846452640546818) | 63 行；去空白后 1937 字符全等 |
| [浮光](../scores/General/%E6%B5%AE%E5%85%89.qinscore) / [EN](../scores/General/Fleeting%20Light.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/video/BV1S1421f7K5/) | 作者四条回复共 66 行；1990 个非空白字符全等 |
| [生命线](../scores/General/%E7%94%9F%E5%91%BD%E7%BA%BF.qinscore) / [EN](../scores/General/Lifeline.qinscore) | 是星璃啦 | [原始发布页](https://www.bilibili.com/opus/814527538234654722) | 76 行；去空白后 2012 字符全等 |
| [精卫](../scores/genshin/%E7%B2%BE%E5%8D%AB.qinscore) / [EN](../scores/genshin/Jingwei.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/video/BV1Lm4y127zY/) | 作者五页回复共 80 行；去空白后 2634 字符全等 |
| [红色高跟鞋](../scores/General/%E7%BA%A2%E8%89%B2%E9%AB%98%E8%B7%9F%E9%9E%8B.qinscore) / [EN](../scores/General/Red%20High%20Heels.qinscore) | 是星璃啦 | [原始发布页](https://www.bilibili.com/opus/977139587096772613) | 74 行中 73 行全等；1 行少一对方括号 |
| [美人鱼 · 沃](../scores/genshin/%E7%BE%8E%E4%BA%BA%E9%B1%BC%20%C2%B7%20%E6%B2%83.qinscore) / [EN](../scores/genshin/The%20Little%20Mermaid%20%C2%B7%20Wo.qinscore) | 长野原烟花小店（视频发布者） | [维护者提供的视频](https://www.bilibili.com/video/BV1w5aP6wEDY/) | 导入来源已确认；全文比对未完成 |
| [让风告诉你](../scores/General/%E8%AE%A9%E9%A3%8E%E5%91%8A%E8%AF%89%E4%BD%A0.qinscore) / [EN](../scores/General/Let%20the%20Wind%20Tell%20You.qinscore) | 烁点 | [原始发布页](https://www.bilibili.com/video/BV1F34117745/) | 简介与两条作者评论共 108 行；2699 个非空白字符全等 |
| [赤伶](../scores/General/%E8%B5%A4%E4%BC%B6.qinscore) / [EN](../scores/General/The%20Crimson%20Actor.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/opus/840114806163767316) | 69 行；去空白后 1877 字符全等 |
| [起风了](../scores/General/%E8%B5%B7%E9%A3%8E%E4%BA%86.qinscore) / [EN](../scores/General/The%20Wind%20Rises.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/opus/834815576477007892) | 依原文展开反复段后，1460 个非空白字符全等 |
| [超时空辉夜姬 · 星海降临](../scores/genshin/%E8%B6%85%E6%97%B6%E7%A9%BA%E8%BE%89%E5%A4%9C%E5%A7%AC%20%C2%B7%20%E6%98%9F%E6%B5%B7%E9%99%8D%E4%B8%B4.qinscore) / [EN](../scores/genshin/Super%20Dimension%20Princess%20Kaguya%20%C2%B7%20Descent%20of%20the%20Starry%20Sea.qinscore) | 我是七四九 | [原始发布页](https://www.bilibili.com/opus/1171475303793426439) | 105 行中 103 行全等；2 行各补一个左括号 |
| [银月之庭 · 新月的摇篮曲](../scores/genshin/%E9%93%B6%E6%9C%88%E4%B9%8B%E5%BA%AD%20%C2%B7%20%E6%96%B0%E6%9C%88%E7%9A%84%E6%91%87%E7%AF%AE%E6%9B%B2.qinscore) / [EN](../scores/genshin/Court%20of%20the%20Silver%20Moon%20%C2%B7%20Lullaby%20of%20the%20New%20Moon.qinscore) | 指尖灬旋律丿 | [原始发布页](https://www.bilibili.com/opus/1120664161368408069) | 43 行；去空白后 818 字符全等 |
| [鸳鸯戏](../scores/General/%E9%B8%B3%E9%B8%AF%E6%88%8F.qinscore) / [EN](../scores/General/Mandarin%20Ducks%27%20Play.qinscore) | 解梦铃 | [维护者提供的视频](https://www.bilibili.com/video/BV1p44y1F7J8/) | 导入来源已确认；全文比对未完成 |

## 匹配证据与版本差异

### 生命线

- 来源：[Lifeline丨生命线（原神琴谱）](https://www.bilibili.com/opus/814527538234654722)；发布者：是星璃啦。
- 证据：76 行；去空白后 2012 字符全等。
- 署名：键盘谱发布者：是星璃啦。
- 记录：全文比较使用维护时保存的原帖快照；关联演奏视频 BV1DM4y1L7ic 确认发布者。视频页有转载限制。

### 超时空辉夜姬 · 星海降临

- 来源：[原琴谱《超时空辉夜姬！》插入曲「星降る海」](https://www.bilibili.com/opus/1171475303793426439)；发布者：我是七四九。
- 证据：105 行中 103 行全等；2 行各补一个左括号。
- 署名：原帖注明改编自釉攸，作曲 Aqu3ra。
- 记录：按非空谱行计，仓库第 35 行在 QAB) 前、第 43 行在 XB) 前各补一个左括号；原帖 3662 个非空白字符，仓库 3664。其余符号序列相同。

### 银月之庭 · 新月的摇篮曲

- 来源：[银月之庭BGM「少女哼的歌」风物之诗琴简谱+键盘谱](https://www.bilibili.com/opus/1120664161368408069)；发布者：指尖灬旋律丿。
- 证据：43 行；去空白后 818 字符全等。
- 署名：键盘谱：指尖灬旋律丿；关联演奏页注明原曲为 HOYO-MiX。
- 记录：原帖明确写有“本文为我原创，未经授权禁止转载”。

### 奥黛塔堆雪人 · 沃

- 来源：[沃雅妮莎亲自演唱：奥黛塔，快陪我去堆个雪人吧。（附谱）原琴合奏](https://www.bilibili.com/video/BV11Rhs6hESo/)；发布者：指尖灬旋律丿。
- 证据：作者置顶评论 18 行；去空白后 166 字符全等。
- 署名：准确版本为作者置顶评论中的单音谱。
- 记录：原谱在作者 2026-09-24 09:44 置顶、以“谱子来啦:”开头的评论中。cv52730114 是另一伴奏版本，不能代替当前单音谱来源。视频页有转载限制。

### 寄明月

- 来源：[《寄明月》风物之诗琴简谱+键盘谱](https://www.bilibili.com/opus/846763505499504663)；发布者：指尖灬旋律丿。
- 证据：113 行；去空白后 2742 字符全等。
- 署名：键盘谱发布：指尖灬旋律丿；关联视频署名原曲为 S.I.N.G。
- 记录：作者演奏视频 BV1yw411m7G5 的谱子链接指向本原帖（cv26803038）。原帖明确写有“本文为我原创，未经授权禁止转载”。

### 精卫

- 来源：[《精卫》原神演奏及作者文字谱](https://www.bilibili.com/video/BV1Lm4y127zY/)；发布者：指尖灬旋律丿。
- 证据：作者五页回复共 80 行；去空白后 2634 字符全等。
- 署名：关联视频注明原曲词、曲为“30年前，50年后”。
- 记录：作者 2023-04-20 17:20 置顶“文字版：”，根评论 ID 161620591984；其 17:21—17:22 的五条键盘谱回复组成全文。视频页有转载限制。

### 起风了

- 来源：[《起风了》风物之诗琴简谱+数字键盘谱](https://www.bilibili.com/opus/834815576477007892)；发布者：指尖灬旋律丿。
- 证据：依原文展开反复段后，1460 个非空白字符全等。
- 署名：关联视频注明日文原曲高桥优；中文版原唱买辣椒也用券、填词米果。
- 记录：原文 37 行：8 行前奏与 29 行主体；按原帖反复指示将主体再演奏一次，与仓库全谱相同。

### 赤伶

- 来源：[《赤伶》风物之诗琴简谱+键盘谱](https://www.bilibili.com/opus/840114806163767316)；发布者：指尖灬旋律丿。
- 证据：69 行；去空白后 1877 字符全等。
- 署名：关联演奏视频署词为清彦、曲为李建衡；键盘谱发布者为指尖灬旋律丿。
- 记录：对应作者演奏视频 BV13N4y1Q7o8。已排除是星璃啦 cv14109053 的同名单音版，不能将其作者归给本谱。

### 让风告诉你

- 来源：[原神风物之诗琴《让风告诉你》附谱](https://www.bilibili.com/video/BV1F34117745/)；发布者：烁点。
- 证据：简介与两条作者评论共 108 行；2699 个非空白字符全等。
- 署名：键盘 1、2、3 均由烁点本人发布。
- 记录：键盘1在视频简介；键盘2为作者置顶评论 101642909264；键盘3为作者回复 101642919984。完整拼接后符号序列一致。视频有转载限制。

### 歌唱祖国

- 来源：[《歌唱祖国》琴谱整合](https://www.bilibili.com/opus/1033846452640546818)；发布者：是星璃啦。
- 证据：63 行；去空白后 1937 字符全等。
- 署名：键盘谱发布者：是星璃啦。
- 记录：旧文章号 cv40707860，关联视频 BV1EaKTeoE1N 的作者置顶指向该文。

### 红色高跟鞋

- 来源：[《红色高跟鞋》完整版【琴谱整合】](https://www.bilibili.com/opus/977139587096772613)；发布者：是星璃啦。
- 证据：74 行中 73 行全等；1 行少一对方括号。
- 署名：是星璃啦在指尖灬旋律丿版基础上修改并补全；基础版演奏页署名词曲及演唱蔡健雅。
- 记录：旧文 cv38718063。第 45 个非空谱行来源为 (GW)[W(SE)]，仓库为 (GW)W(SE)；来源 2154、仓库 2152 个非空白字符。其余序列一致，本次不修改演奏谱面。

### 浮光

- 来源：[《浮光》原神演奏（附谱）](https://www.bilibili.com/video/BV1S1421f7K5/)；发布者：指尖灬旋律丿。
- 证据：作者四条回复共 66 行；1990 个非空白字符全等。
- 署名：键盘谱发布：指尖灬旋律丿；视频简介署曲作者为 Jannik。
- 记录：作者置顶 208537986624 下的四条键盘回复依次为 208537997008、208538179808、208538198640、208538206176。完整连接后与仓库全谱相同。

## 维护者确认来源，尚未完成全文比较

### 美人鱼 · 沃

维护者明确提供的导入来源为[沃雅妮莎/美人鱼/琴谱](https://www.bilibili.com/video/BV1w5aP6wEDY/)，视频发布者为**长野原烟花小店**。保存时移除了分享链接中的跟踪参数。

已展开页面置顶曲谱评论的 5 条回复和另一条曲谱评论的 6 条回复，未取得完整键盘和弦谱、谱图或上游编配署名。评论中的短谱由“永远不放弃的小寒”和“好姐姐丽薇歌塔”等用户发表；这些短旋律不能证明当前完整和弦谱的编配归属。

因此可记录视频是维护者确认的导入来源，但**不能据此把视频发布者写成已确认的完整谱面编配作者，也不能声称全文一致**。同名[另一视频](https://www.bilibili.com/video/BV1Tiau6pEak/)没有补足该证据。

### 鸳鸯戏

维护者提供的来源为[【原琴演奏】《鸳鸯戏》-太想进步了！（附谱）](https://www.bilibili.com/video/BV1p44y1F7J8/)，作者**解梦铃**（UID 9210665），发布于 2024-01-30 17:43:34（北京时间）。

作者置顶评论 `205681876416` 指向[公开笔记 cv30514188](https://www.bilibili.com/read/cv30514188/)。置顶摘要的前三个完整谱行与仓库相同，第四行被截断；正文接口返回限频后已停止继续请求。仓库全文为 48 个非空谱行、896 个非空白字符，**尚未完成全文对应检查**。

## 便于复核的补充入口

- 《生命线》：[作者演奏视频](https://www.bilibili.com/video/BV1DM4y1L7ic/)，与原帖快照交叉核对发布者。
- 《寄明月》：[作者演奏视频](https://www.bilibili.com/video/BV1yw411m7G5/)，简介谱子链接指向索引中的原帖。
- 《起风了》：[原作者演奏视频](https://www.bilibili.com/video/BV1j34y1m7xf/)及[公开文章正文](https://api.bilibili.com/x/article/view?id=26054789)。
- 《赤伶》：[作者演奏视频](https://www.bilibili.com/video/BV13N4y1Q7o8/)。同名的 cv14109053 为另一编配，已排除。
- 《让风告诉你》：[作者置顶评论](https://api.bilibili.com/x/v2/reply?type=1&oid=423978897&sort=2)及[作者楼中回复](https://api.bilibili.com/x/v2/reply/reply?type=1&oid=423978897&root=101642909264&ps=20)。
- 《歌唱祖国》：[作者演奏视频](https://www.bilibili.com/video/BV1EaKTeoE1N/)及[公开文章正文](https://api.bilibili.com/x/article/view?id=40707860)。
- 《红色高跟鞋》：[完整版演奏与改编说明](https://www.bilibili.com/video/BV1i34ReMENs/)、[被其引用的基础版](https://www.bilibili.com/video/BV1Y44y1g7sK/)及[公开文章正文](https://api.bilibili.com/x/article/view?id=38718063)。
- 《浮光》：[作者四页键盘谱回复串](https://api.bilibili.com/x/v2/reply/reply?type=1&oid=1600681129&root=208537986624&ps=20)。
