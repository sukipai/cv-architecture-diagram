# cv-architecture-diagram

[English](./README.md) · 简体中文

面向计算机视觉顶会/顶刊论文的 Agent Skill（兼容 **Antigravity**、**Claude Code**、**Codex** 等支持 `SKILL.md` 的编程代理），按精确 LaTeX 印刷宽度（`2 SVG units = 1 pt`）绘制**零 AI 流程图质感、真正贴合 CV 论文手绘水准**的神经网络框架图。

重点面向 **Pansharpening（全色锐化）**、**红外与可见光/多模态图像融合（IVF/MIF）**、**超分辨率与图像恢复（SR/Restoration）**、**MTF 物理退化深度展开**，以及 CNN / Transformer / Mamba / Diffusion 视觉主干网络。

---

## 核心设计理念（彻底去除 AI 质感）

1. **参考图绝对优先（会议参数仅锁物理宽度 `pt`）**：不再把会议与固定莫兰迪网页卡片绑死。动笔前先读取目标参考图（用户给定参考图，或 [`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md) 中的 84 篇实拍顶会原图），克隆其**描边风格**（如 `FDMamba`/`PAN-Crafter` 的 `0.5pt` 利落细黑描边、`S2BNet` 的彩边微阴影悬浮标题签、`ARNet` 的白底彩框或 `ScaleFormer` 的无框胶囊）、**衬线/无衬线字体**、**容器层级**与**跨模块同色索引**。
2. **完全开放全栈 Python 生态（`cv_ops.py` + `numpy`/`cv2`/`PIL`/`matplotlib`/原生 SVG）**：解除“仅限标准库预制积木”的束缚。使用 `scripts/cv_ops.py` 直接从真实图像实时计算 **2D FFT 对数幅度谱**、**2D Haar 小波 `LL/LH/HL/HH` 子带图**、**高频残差/Sobel 细节图**、**伪彩色激活图**、**3D 透视斜切多波段图像片（`perspective_image_slab`）**、**编号遥感补丁网格**、**可变形卷积采样核微缩图**，并通过 `rich_math` 渲染带分式、顶标（`\bar{A}`, `\hat{x}_H`）与多行排版的真矢量公式。
3. **真正的 CV 紧凑张量视觉语法**：通过 `layer_stack` 将连续算子（如 `[LayerNorm | SiLU | Conv 3×3]`）绘制为紧贴排布的紧凑层条组（**中间零碎箭头**），彻底告别 Mermaid 流程图感；`render_and_audit.py` 仅严守真实印刷硬指标（精确 `pt` 宽度、单页 PDF、字号下限、零越界），完全放行细黑描边、双层功能分区虚线框与多分支色彩呼应。

---

## 支持的会议与期刊（精确 LaTeX 物理宽度）

| 会议 / 期刊 | 布局与精确印刷宽度 | 物理尺寸 |
| :--- | :--- | :--- |
| **CVPR / ICCV** | `double` `495.0 pt` · `single` `236.25 pt` | `6.875 in` / `3.281 in` |
| **ECCV** | `full` `345.8 pt` · `half` `168.0 pt` | `12.2 cm` / `5.93 cm` |
| **NeurIPS / ICLR** | `full` `396.0 pt` · `half` `190.8 pt` | `5.5 in` / `2.65 in` |
| **ICML** | `double` `486.0 pt` · `single` `234.0 pt` | `6.75 in` / `3.25 in` |
| **IEEE TPAMI / TGRS** | `double` `515.5 pt` · `single` `252.0 pt` | `7.16 in` / `3.50 in` |

---

## 快速验证与使用

```bash
# 运行完整单元测试与无头 Chrome PDF 精确尺寸校验
python3 scripts/test_cv_arch.py -v

# 导出单页精确宽度矢量 PDF + 300-DPI PNG 并执行印刷/去流程图审计
python3 scripts/render_and_audit.py figures/fig2.svg \
  --venue tgrs --layout double --dpi 300 --strict --de-ai
```

---

## 开源协议

基于 [MIT License](./LICENSE) 开源。
