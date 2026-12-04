# cv-architecture-diagram

[English](./README.md) · 简体中文

面向计算机视觉顶会/顶刊论文的 Agent Skill（兼容 **Antigravity**、**Claude Code**、**Codex** 等支持 `SKILL.md` 的编程代理），按精确 LaTeX 印刷宽度（`2 SVG units = 1 pt`）绘制**零 AI 流程图质感、真正贴合 CV 论文手绘水准**的神经网络框架图。

重点面向 **Pansharpening（全色锐化）**、**红外与可见光/多模态图像融合（IVF/MIF）**、**超分辨率与图像恢复（SR/Restoration）**、**MTF 物理退化深度展开**，以及 CNN / Transformer / Mamba / Diffusion 视觉主干网络。

---

## 核心设计理念（v3：首遍即出高质量顶会图）

1. **80/20 底座分工（锁死排版物理，放开核心机制手绘）**：`ArchCanvas` 仅负责锁定 20% 印刷硬约束（精确 `pt` 宽度、`rx=2.2–2.8` 学术细线直角、`corner_r=0.0` 锐利 `90°` 折线、`row`/`col`/`ortho_connect` 与自底向上 `fit_group_bbox`），**严禁用通用 `module_box` 拼装核心创新模块**——每张 `Fig. 2` 必须使用原生 SVG `<path>`/`<polygon>` + `cv_ops.py` 真实特征计算 + `rich_math` 手写论文特有的数学机制图。
2. **真实样本图像与全栈信号计算（`cv_ops.py` + `numpy`/`cv2`）**：在 `references/assets/` 内置真实遥感与自然图像样本，彻底淘汰矢量假图与卡通图标（仅保留 4 个学术参数状态符号），直接计算 **2D FFT 频谱**、**2D Haar 小波子带**、**高频残差** 与 **3D 透视图像切片**。
3. **强制双阶段闭环与几何碰撞审计（`v1_draft` → 独立审稿 → `v2_final`）**：严禁首遍草稿直接交付；生成 `v1_draft.png` 后强制对照 [`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md) 真图做对抗式挑刺并精修为 `v2_final`，同时 `render_and_audit.py` 自动拦截盒内文字溢出、节点重叠、空洞虚线框、画布大面积留白与大圆角卡片。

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
