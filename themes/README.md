<h2 align="center">📚 装帧一览 · 装幀見本</h2>

<p align="center"><sub>同一本书，可以有不同的封面。点开就能预览；主页现在用的是哪一套，看 <code>themes/ACTIVE</code>。</sub></p>

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./bungaku/"><img src="../assets/bungaku/cover.svg" alt="文学版封面" width="100%" /></a>
<h3>📖 文学版 · bungaku</h3>
<sub>第二版 · 2026-12-03</sub>
<p>把主页做成一本文库本：竖排封面、四百字原稿用纸、文豪书架、四季俳句、奥付。</p>
<a href="./bungaku/">预览 →</a>
</td>
<td width="50%" align="center" valign="top">
<a href="./moonlit/"><img src="../moonlit-workshop.jpg" alt="月下工房版头图" width="100%" /></a>
<h3>🌙 月下工房版 · moonlit</h3>
<sub>初版 · 2026-11-08</sub>
<p>月夜、樱花、白发神官与小狐狸；月下放映室、台词留声机、点唱机。</p>
<a href="./moonlit/">预览 →</a>
</td>
</tr>
</table>

### 怎么给主页换装帧

**在网页上点（推荐）**

1. 打开仓库的 **Actions** 页面
2. 左边选 **切换主页装帧 · Switch profile theme**
3. 点右边的 **Run workflow**，在下拉框里选 `bungaku` 或 `moonlit`，确认

几十秒后，根目录的 `README.md` 就会换成那一套，个人主页随之换装。

**在本地用命令行**

```bash
./scripts/switch-theme.sh            # 列出所有装帧，* 是当前这套
./scripts/switch-theme.sh moonlit    # 换成月下工房版
./scripts/switch-theme.sh bungaku    # 换成文学版
git add README.md themes/ACTIVE && git commit -m "换装帧" && git push
```

### 要改内容的话

- **改文字**：改 `themes/<装帧名>/README.md`，不要直接改根目录的 `README.md`（它是生成出来的，下次切换会被覆盖）。改完再运行一次切换。
- **改文学版图里的日文**（封面、原稿、书架、俳句、奥付）：改 `scripts/bungaku/build.py` 顶部的文字，然后运行 `python3 scripts/bungaku/build.py`。需要 Python 包 `uharfbuzz`、`fonttools`，以及 Noto Serif CJK 字体（Ubuntu：`apt-get install fonts-noto-cjk`）。
- **加一套新装帧**：新建 `themes/<新名字>/README.md`，图片和链接都写成 `../../路径`；再把名字加进 `.github/workflows/switch-theme.yml` 的 `options` 里。
