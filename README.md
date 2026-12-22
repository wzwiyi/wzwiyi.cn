# wzwiyi.cn 试验站（A 方案：GitHub + Pages CMS）

这是给 `wzwiyi.cn` 做的**试验站**，用 GitHub Pages 托管、Pages CMS 做后台。目标是验证「能不能在完全不碰服务器、不装插件的情况下，自己改产品、传图片、发博客」。

> 试验阶段 `trialMode: true`，全站 `noindex`，**不会被 Google 收录**，不影响未来的正式站。等确认好用，再决定要不要转正。

---

## 一、这套方案是怎么跑起来的（30 秒看懂）

```
你在 Pages CMS 后台改内容 / 传图片 / 发博客
        ↓ 自动提交到 GitHub 仓库
GitHub Actions 自动运行 build.py
        ↓ 把数据重新生成成静态 HTML
发布到 GitHub Pages → wzwiyi.cn 看到更新
```

- **你不需要碰服务器、不需要装 WordPress、不需要懂代码。**
- 你只需要：在网页后台（Pages CMS）像填表一样改内容，保存，网站几十秒后自动更新。
- 稳定性：成品是纯静态 HTML，没有数据库、没有插件，不会像现在 `wzwiyi.com` 那样 503。

---

## 二、目录结构（心里有数即可，不用改）

| 路径 | 作用 |
|---|---|
| `data/settings.json` | 站点设置：公司名、电话、邮箱、社交链接、首页文案、优势、流程、认证、关于我们 |
| `data/products.json` | 162 个产品：型号、标题、分类、图片、规格 |
| `content/posts/*.md` | 博客文章（一篇一个文件） |
| `assets/img/` | 所有图片（产品图 + 站点图 + 背景底景），后台上传的产品图进这里 |
| `assets/img/bg/` | 各深色区块的背景底景（已压暗处理好的成品，直接可用） |
| `assets/css/`、`assets/js/` | 样式和脚本（一般不用动） |
| `assets/css/theme.css` | **品牌色主题**（改这里就能整体换色，见第七节） |
| `assets/css/template.css` | **模板视觉语言**（首页 + 内页共用的区块样式） |
| `.pages.yml` | Pages CMS 的「后台表单元数据」——定义后台能改哪些字段 |
| `build.py` | 生成脚本：把上面的数据变成静态 HTML |
| `make_backgrounds.py` | 背景底景处理脚本（只有换背景图时才需要跑，见第六节） |
| `make_logos.py` | 生成深色/浅色两套 logo（换 logo 时才需要跑） |
| `upgrade_products.py` | 一次性数据升级脚本（已跑完，除非重新抓取旧站数据否则不用再跑） |
| `.github/workflows/deploy.yml` | 自动部署脚本：push 后自动重建并发布 |
| `site/` | 生成产物（**不用手动改，已在 .gitignore 里，不提交**） |

---

## 三、本地预览（在你自己电脑上先看效果）

```bash
cd wzwiyi-cn-a

# 1) 重新生成站点（改了 data/ 或 content/ 里的东西后运行）
python build.py

# 2) 检查有没有断链（可选，但建议）
python check_links.py

# 3) 本地起一个预览服务，浏览器打开 http://127.0.0.1:8811
python -m http.server 8811 --bind 127.0.0.1 --directory site
```

`site/` 是生成出来的，随时可以删掉重建，改数据不会丢。

---

## 四、上线步骤（注册好 GitHub 后照着做，按顺序）

### 第 1 步：创建仓库

1. 打开 GitHub，点右上角 `+` → `New repository`。
2. Repository name 填：`wzwiyi.cn`（或任意名字，比如 `wiyi-site`）。
3. 选 **Public**（Pages 免费版要求公开仓库；介意的话之后可升级）。
4. **不要**勾选 "Add a README file" —— 保持空仓库。
5. 点 `Create repository`。

### 第 2 步：把本地文件传上去

在当前目录执行（把 `YOUR_USERNAME` 换成你的 GitHub 用户名）：

```bash
cd wzwiyi-cn-a
git init
git add .
git commit -m "initial site"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/wzwiyi.cn.git
git push -u origin main
```

> 传上去后，去仓库的 `Actions` 标签页看一眼，会有一条 "Build and deploy to GitHub Pages" 在跑。绿色勾 ✅ 就说明生成成功。

### 第 3 步：开启 GitHub Pages

1. 仓库页面点 `Settings`（设置）→ 左侧 `Pages`。
2. Build and deployment 里，Source 选 **GitHub Actions**。
3. （先不用填自定义域名，等第 5 步 DNS 生效后再填。）

### 第 4 步：授权 Pages CMS（后台）

1. 打开 `https://app.pagescms.org`，点 `Sign in with GitHub`。
2. 授权它访问你的仓库（第一步建的那个）。
3. 进入后应该能看到三个可编辑区块：**Site settings / Products / Blog posts**——这就是 `.pages.yml` 生效了。
4. 如果没自动识别，点 `Add repository` 手动选仓库，它会读取根目录的 `.pages.yml`。

### 第 5 步：把 wzwiyi.cn 指过来（DNS）

登录你买域名的平台（西部数码），给 `wzwiyi.cn` 加下面 4 条 **A 记录**（主机记录填 `@`）：

```
@   A   185.199.108.153
@   A   185.199.109.153
@   A   185.199.110.153
@   A   185.199.111.153
```

再加一条 `www` 的 **CNAME 记录**（主机记录填 `www`）：

```
www CNAME   YOUR_USERNAME.github.io
```

> ⚠️ 这些只加 A / CNAME 记录，**不要动现有的 MX 邮箱记录**——`wzwiyi.cn` 的企业邮箱靠 MX 收信，删了就收不到邮件了。

DNS 生效（几分钟到几小时）后，回到 GitHub 仓库 `Settings → Pages → Custom domain`，填入 `wzwiyi.cn`，保存，并勾选 **Enforce HTTPS**。

### 第 6 步：验证

打开 `https://wzwiyi.cn`，应该能看到和本地预览一样的页面。用手机也打开一次看响应式。

---

## 五、日常怎么用后台改东西（这才是重点）

| 我想做的事 | 在 Pages CMS 里怎么操作 |
|---|---|
| 改公司电话 / 邮箱 / 地址 / 首页文案 | 打开 **Site settings** → 改对应字段 → Save |
| 改页眉的联系方式 | Site settings 里改 `phone` / `email`，页眉自动同步 |
| 换社交平台链接（脸书 / 领英 / YouTube） | Site settings → **Social media links** → 改对应 URL → Save |
| 改优势卖点 / 订单流程 / 认证证书 | Site settings → **Advantages / Order process steps / Certifications**（可增删条目） |
| 加一个产品 | 打开 **Products** → Add → 填型号、标题、分类、传图片、写规格 → Save |
| 改 / 删一个产品 | 打开 **Products** → 点那条记录 → 修改或 Delete |
| 发一篇博客 | 打开 **Blog posts** → Add → 填标题、日期、分类、正文（支持 Markdown）→ Save |
| 换一张图片 | 在对应字段点图片上传，图片会进 `assets/img/` |
| 让文章先不发布 | Blog posts 里把 `draft` 勾上 |

**保存后会发生什么**：Pages CMS 自动在 GitHub 生成一个提交 → GitHub Actions 自动重建 → 几十秒后 `wzwiyi.cn` 显示新内容。全程你不用碰命令行。

---

## 五点五、全站页面结构（已按参考模板统一改版）

首页和所有内页现在用**同一套视觉语言**，不再是"首页改了、内页没改"：

| 区块 | 首页 | 内页 |
|---|---|---|
| 深色底景 Hero（衬线大标题 + 描边按钮 + 竖排 Online Service） | ✅ | ✅ 所有内页统一 |
| 白色衬线大标题区块 | ✅ | ✅ |
| 深灰底景产品横排 | ✅ | ✅ 产品详情页改成「相关型号」横排 |
| 2×2 优势网格 + 右侧品牌色强调块 | ✅ | ✅ About 页同样调用 |
| 深色底景横幅 + 双描边按钮 | ✅ | ✅ |
| 白色方形网格（直角卡片） | ✅ | ✅ |
| 品牌色「Please leave your request!」请求条 | ✅ | ✅ 所有内页统一 |
| 四栏页脚 + 底部导航条 + 社交图标 | ✅ | ✅ |

**内页清单**（共 173 页）：

- `index.html` — 首页
- `products.html` — 产品总览（含 5 个分类磁贴 + 筛选 + 162 个型号）
- `products/<型号>/index.html` — 162 个产品详情页（图 + 参数表 + 相关型号）
- `about.html` — 关于我们（故事 + 数据条 + 优势 + 流程 + 认证）
- `blog.html` — 博客列表
- `blog/<slug>/index.html` — 6 篇博客正文
- `contact.html` — 联系我们（左侧深色联系卡 + 右侧询盘表单）

**产品数据已补全**：162 个型号的标题全部唯一（原来有 43 个都叫 "Hand Dryer"，不利 Google 收录），100 个型号带完整参数表，其余 62 个按型号规律补了描述性标题和通用参数（标注 "Available on request"，不编造具体参数）。

---

## 六、上线前必须替换的 3 个占位项

1. **社交平台链接**（现在是占位的 `https://www.facebook.com/` 等，点了会跳到网站首页）：
   - 在 Pages CMS 的 **Site settings → Social media links** 里填上真实地址：
     - Facebook：公司主页完整 URL
     - LinkedIn：公司主页完整 URL
     - YouTube：频道完整 URL
   - 页脚 FOLLOW 区的三个图标会自动更新。

2. **询盘表单的 Web3Forms key**（现在是占位的 `YOUR_ACCESS_KEY_HERE`，提交只会弹演示提示，收不到邮件）：
   - 去 `https://web3forms.com` 用你的 `info@wzwiyi.cn` 注册，拿到 Access Key。
   - 把 `data/settings.json` 里加一个字段（或直接在生成后的表单里）替换掉占位值。
   - ⚠️ 试验阶段可以不管；正式收询盘前必须做。

3. **canonical 链接**：试验阶段因为 `noindex` 不影响收录。正式上线前确认每个页面的 canonical 指向各自真实 URL。

---

## 六点四、Logo（深浅两套）

- `assets/img/site/logo.webp` — 原始 logo（透明底，蓝色图标 + 蓝色字标 + 白色笔画）。
- `assets/img/site/logo-dark.png` — **深色背景版**（页眉用），蓝色提亮到 `rgb(86,150,232)`，保证在黑色导航栏上清晰。
- `assets/img/site/logo-light.png` — 浅色背景版，原色保留。

页眉已经用 `logo-dark.png`。**如果以后换 logo**：把新图存成 `assets/img/site/logo.webp`，然后运行 `python make_logos.py` 重新生成两套，再 `python build.py`。

> 之前的 bug 是 CSS 里写了 `filter: grayscale(1) brightness(2.4)`，把 logo 变灰了——这个滤镜已经删掉。

---

## 六点五、背景底景（各深色区块的头图）

首页和内页的深色区块用的是真实卫浴场景图做底景，压暗后作为背景，文字压在最上层。

| 文件 | 用途 | 原图 |
|---|---|---|
| `assets/img/bg/hero-home.jpg` | 首页 Hero 底景 | 黑金高端洗手台 |
| `assets/img/bg/hero-inner.jpg` | 内页 Hero 底景（About） | 酒店双干手器洗手台 |
| `assets/img/bg/strip-wide.jpg` | 首页产品横排区底景 | 牛津电烘风机长廊 |
| `assets/img/bg/banner-wide.jpg` | 首页中间横幅底景 | 感应皂液器场景 |
| `assets/img/bg/about-facility.jpg` | Blog / Contact 页 Hero 底景 | 黑白感应龙头长排 |
| `assets/img/bg/section-rhythm.jpg` | Products / Contact 页 Hero 底景 | 壁挂干手器阵列 |

**要换背景图怎么办**：

1. 把新图放到本机任意位置；
2. 打开 `make_backgrounds.py`，在 `SRC` 字典里把对应原图路径改成新图路径；
3. 运行 `python make_backgrounds.py` —— 脚本会自动裁切比例、压暗降饱和、轻度模糊（去水印/去杂乱）、压缩成 JPG；
4. 运行 `python build.py` 重新生成。

> 脚本里已经配好了每张图的**裁切焦点**（`PLATES` 里的 `crop_focus_x/y`），换图后如果主体被裁掉了，把焦点值往主体方向调（0=左/上，0.5=居中，1=右/下）即可。

---

## 七、换品牌色（主题）

全站强调色都走 `assets/css/theme.css` 里的变量，改一处即可整体换色：

```css
[data-theme="navy"] {
  --brand: #1e4b8f;        /* 主色：导航高亮、CTA 条、图标、按钮 */
  --brand-d: #163a70;      /* 深色变体：hover */
  --brand-t: #eaf0f9;      /* 浅色底 */
  --brand-line: #b9cbe6;   /* 淡色边框：卡片 hover */
  --brand-rgb-v: 30, 75, 143;  /* RGB 三元组，供 rgba() 做透明变体 */
}
```

**内置三套主题**（在 `build.py` 的 `page(..., theme='navy')` 里切换）：

| theme | 主色 | 说明 |
|---|---|---|
| `navy` | `#1e4b8f` 暗蓝 | **当前使用**。卫浴/水暖行业国际主流配色，专业可信 |
| `green` | `#1f6b4a` 墨绿 | 环保/无接触联想，适合走绿色认证叙事的买家 |
| `teal` | `#145e63` 青蓝 | 偏科技/医疗感，适合强调智能感应产品线 |

换主题最简单的方式：改 `build.py` 里 `page()` 的默认值 `theme='navy'` → `theme='green'`，重新跑 `build.py`。

> 注意：`--brand-rgb-v` 必须跟 `--brand` 的 RGB 一致，否则半透明效果（阴影、hover 光晕）会偏色。

---

## 七、已知取舍（说清楚，免得踩坑）

- **GitHub 访问慢**：国内打开 github.com 有时要等，但 Pages CMS 和已部署的网站是正常速度。日常改内容走 Pages CMS，基本不卡。
- **仓库必须 Public**：免费 GitHub Pages 的硬性要求。产品图和文案都是公开的，问题不大；介意的话要开 GitHub Pro。
- **不适合频繁大改结构**：改栏目、改样式要动 `.pages.yml` 和脚本，得找人改代码；日常改文字/图片/产品/博客完全没问题。
- **这是试验站**：先跑通「后台改 → 网站变」这条链路。要不要转正、`wzwiyi.com` 怎么办，等试完再决定。
- **62 个型号的参数是通用值**：旧站那批产品页当时抓不到（503），参数表写的是「Available on request」。等你给出真实参数，在 Products 后台补上即可，不用改代码。
- **产品图带自家水印**：图上左下角是工厂自己打的 `wzwiyi` 水印（防盗图用）。这在 B2B 行业正常，保留即可。
