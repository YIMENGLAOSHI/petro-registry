# petro-registry · 千界花园 P 系（石油替代 / Power-to-X）

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃(active) · `CSV/JSON` · 生成 2026-12-14 · **工程线**
> 🏠 [YIMENGLAOSHI](https://github.com/YIMENGLAOSHI) ｜ 🗂 [garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

## 一句话
P 系运营层：16 仓状态机 + 可开工判定，复用 garden-registry 列口径。

## 内容
- `data/repos.csv`：name,tier,kind,axis,purpose,state,…,out_links,in_links
- `data/summary.json`：汇总 + 门控
- `evidence/anchors.json`：DOI/commit/PR 锚点（建后回填）

## 四态状态机
`proposed → building → active → archived`

## 当前
- active：petro-templates / petro-registry / petro-crosswalk / petro-index（tier-0，4 仓）
- building：tier-1 / tier-2 全部 12 仓（见 `data/repos.csv`）
- proposed：暂无

## 关联
[garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)（母法） · [petro-index](https://github.com/YIMENGLAOSHI/petro-index)
