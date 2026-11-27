# cv-architecture-diagram

[English](./README.md) · 简体中文

面向计算机视觉论文的 Agent Skill（兼容 **Antigravity**、**Claude Code**、**Codex** 及所有支持 `SKILL.md` 的编程代理），用于按精确 LaTeX 印刷宽度绘制 **8 大 AI/CV 顶会与 IEEE 顶刊** 标准的现代神经网络框架图。

重点面向 **Pansharpening（全色锐化）**、**红外与可见光/多模态图像融合（IVF/MIF）**、**超分辨率与图像恢复（SR/Restoration）**、**MTF 物理退化深度展开**，以及 CNN / Transformer / Mamba / Diffusion 等通用 2D 视觉主干网络。

---

## 为什么做这个 Skill？

大模型直接生成的论文框架图往往带有浓重的 Tailwind / Figma 网页仪表盘质感——虚线框套虚线框、高饱和彩虹文字与连线、圆形 Web 图标徽章、矢量假图色块。`cv-architecture-diagram` 从底层原语、默认主题到自动化审计全链路落实 **Illustrator / PPT 手绘学术规范**：

- **精确 LaTeX 物理宽度（`2 SVG units = 1 pt`）**：内置 8 大顶会/顶刊精确单栏与双栏宽度，通过无头 Chrome 导出原生单页矢量 PDF（经 `pdfinfo` 校验），插入 LaTeX 零缩放失真。
- **结构原型优先，而非只抄配色**：附带 **84 篇实拍顶会/顶刊框架图视觉解析**（[`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md)，含 44 篇 Pansharpening/HSI-MSI 核心论文），绘图前先锁定 1 篇主参考图的版式骨架、留白密度与胶囊节拍。
- **克制的手绘学术默认参数**：默认纯白画布、最多 1 层虚线容器（`stage_group(fill="none")` + 暗红斜体 `×N`）、95% 深炭黑墨色（`#1F2328`）与纤细箭头（`1.25px`、`junction_dot`、`⊖`）、衬线标题/数学字体（`STIXGeneral`，完整支持 `Φ_θ` 希腊字母下标）、真图优先嵌入以及扁平色块图例条。
- **印刷与去 AI 审美双重审计门禁（`--strict --de-ai`）**：自动检查最小印刷字号（`>= 6.0 pt`）、零重黑 `#000` 边框、零越界、虚线容器嵌套深度 `<= 1`、文字/箭头彩色色相 `<= 2` 种、圆形 Web 图标 `<= 3` 个以及矢量假图代理提醒。
- **零第三方 Python 依赖**：全部脚本仅依赖 Python 3.9+ 标准库，无需 `pip install`，无外部 SVG 图标依赖。

---

## 支持的会议与期刊

| 会议 / 期刊 | 布局与精确印刷宽度 | 视觉风格定位 |
| :--- | :--- | :--- |
| **CVPR** | `double` `495.0 pt` · `single` `236.25 pt` | 柔和无边框莫兰迪粉彩、纯白底板 |
| **ICCV** | `double` `495.0 pt` · `single` `236.25 pt` | 同色系细描边、清晰多分支数据流 |
| **ECCV** | `full` `345.8 pt` · `half` `168.0 pt` | 紧凑 LNCS 单栏竖向胶囊排版 |
| **NeurIPS** | `full` `396.0 pt` · `half` `190.8 pt` | 中性灰白卡片 + 1–2 个克制核心高亮 |
| **ICML** | `double` `486.0 pt` · `single` `234.0 pt` | 冷灰科研配色 + Okabe-Ito 色盲友好强调色 |
| **ICLR** | `full` `396.0 pt` · `half` `190.8 pt` | 通透浅底卡片与序列/Token 表征流 |
| **IEEE TPAMI** | `double` `515.5 pt` · `single` `252.0 pt` | 极浅底/白底彩框、严谨期刊工程风 |
| **IEEE TGRS** | `double` `515.5 pt` · `single` `252.0 pt` | 遥感空间-光谱分层粉彩体系 |

---

## 内置矢量原语图鉴

### 14 种 CV 3D 张量、频域、MTF 与轮廓原语

`scripts/tensors.py` 与 `scripts/canvas.py` 提供带锚点接口的专业视觉原语，涵盖 `cuboid_3d`、`grid_cube_3d`、`feature_stack`、`unet_pyramid`、`freq_spectrum_card`、`blur_kernel_card`、`channel_weights`、`patch_grid`、`masked_grid`、`token_strip`、`isometric_grid`、`attention_matrix`、`noise_map`、`image_card`、`zoom_callout`、`trapezoid_box`、`bowtie_box`、`panel_box`、`junction_dot` 及多种语义连线。

![CV 3D Tensor, Domain & Silhouette Primitives](./references/examples/specimen_tensors.png)

### 30 个按需纯 SVG 微图标

`scripts/icons.py` 内置 30 个 24×24 纯矢量微图标（优先使用无框 `outline` 样式，`badge` 仅按需开启）。默认克制使用——主要在需要区分冻结/可训练分支时使用 `snowflake`/`flame` 或 `lock`/`unlock`。

![CV Architecture Micro-Icon Library](./references/examples/specimen_icons.png)

---

## 快速开始

### 环境依赖

- **Python 3.9+**（仅标准库，无需安装额外包）
- **Google Chrome** 或 **Chromium**（用于无头导出精确宽度的矢量 PDF）
- **Poppler**（提供 `pdftoppm` 与 `pdfinfo`；macOS 可用 `brew install poppler`，Ubuntu 可用 `apt install poppler-utils`）
- **ImageMagick**（`magick`，可选；用于从真实底图物理派生对齐的 `PAN`/`LRMS`/`LMS`/`HRMS`，或裁切参考论文配图）

### 安装方式

根据你使用的编程代理克隆到对应技能目录：

```bash
# Antigravity
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.gemini/config/skills/cv-architecture-diagram

# Claude Code
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.claude/skills/cv-architecture-diagram

# Codex
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.agents/skills/cv-architecture-diagram
```

### 运行自检测试

```bash
python3 scripts/test_cv_arch.py -v
```

运行全部 **29** 项单元测试与端到端 Chrome PDF 渲染测试（覆盖 `--de-ai` 审美门禁及多会议精确 `pdfinfo` 尺寸验证）。

---

## 使用示例

### 1. 直接向 Agent 提需求

> 「请使用 `cv-architecture-diagram` 为 `models/net.py` 中的双流全色锐化网络绘制 IEEE TGRS 双栏 Fig. 2 框架图。版式骨架参考 `FDMamba` 和 `ARNet`，嵌入工作区里的真实样本图 `data/pan.png` 与 `data/lrms.png`，导出 `.pdf`、`.svg` 和 300-DPI `.png` 到 `figures/fig2/`。」

### 2. 手动渲染并执行去 AI 严格审计

```bash
python3 scripts/render_and_audit.py figures/fig2.svg \
  --venue tgrs --layout double --dpi 300 --strict --de-ai
```

### 3. 本地构建实拍论文参考图库（可选）

> **版权说明：** 为尊重论文原作者与出版商版权，本公开仓库不包含第三方论文配图文件（`references/examples/papers/*` 已通过 `.gitignore` 排除）；84 篇论文的完整元信息、arXiv 编号与版式拆解保留在 [`references/examples/PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md) 中。

你可以使用内置脚本从本地 PDF 或公开 arXiv 预印本提取并登记参考图：

```bash
# 从本地 PDF 提取
python3 scripts/fetch_arxiv_figures.py \
  --pdf /path/to/paper.pdf --pages 2 --tag my_pan_fig2 \
  --venue tgrs --paradigm "Pansharpening" --notes "Dual-stream frequency Mamba"

# 从公开 arXiv 预印本提取
python3 scripts/fetch_arxiv_figures.py \
  --arxiv 2503.00467 --pages 3 --tag cvpr25_pan_arnet \
  --venue cvpr --paradigm "Pansharpening" --notes "White-card colored-stroke U-Net"
```

---

## 仓库目录结构

```text
cv-architecture-diagram/
├── SKILL.md                              # Agent 主入口指令（<500 词）
├── README.md                             # 英文文档
├── README_CN.md                          # 中文文档
├── LICENSE                               # MIT 开源协议
├── references/
│   ├── conference-themes.md              # 8 大会议/期刊物理宽度、色板与字体规范
│   ├── cv-paradigms.md                   # 5 类视觉任务框架布局蓝图
│   ├── primitives-catalog.md             # canvas / icons / tensors / CLI 完整 API 手册
│   └── examples/
│       ├── INDEX.md                      # 图库与原语图鉴索引
│       ├── PAPERS_GALLERY.md             # 84 篇顶会/顶刊实拍框架图视觉解析
│       ├── specimen_tensors.png          # 自渲染 14 种张量与轮廓原语图鉴
│       ├── specimen_icons.png            # 自渲染 30 个微图标图鉴
│       └── papers/.gitkeep               # 本地实拍论文参考图存放目录
└── scripts/
    ├── themes.py                         # 8 大顶会/顶刊主题与精确 pt 尺寸定义
    ├── canvas.py                         # 5 层 ArchCanvas、轮廓盒、panel_box 与连线引擎
    ├── tensors.py                        # 14 种 CV 3D 张量、频域、MTF 与放大镜原语
    ├── icons.py                          # 30 个纯 SVG 24×24 按需微图标
    ├── render_and_audit.py               # 无头 Chrome PDF + 300-DPI PNG + --strict --de-ai 审计器
    ├── build_specimens.py                # 原语与图标图鉴可复现构建脚本
    ├── fetch_arxiv_figures.py            # 本地 PDF / arXiv 配图提取与索引登记工具
    └── test_*.py                         # 29 项单元测试与端到端 PDF 渲染测试
```

---

## 开源协议

仓库内全部代码、文档、纯 SVG 微图标、张量原语以及自渲染 API 图鉴（`specimen_tensors.png`、`specimen_icons.png`）均基于 [MIT License](./LICENSE) 开源。
