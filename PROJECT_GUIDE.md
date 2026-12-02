# RWDCat 项目入口

**RWDCat**（Radio White Dwarf Catalog）汇集射电白矮星系统及相关候选体的射电观测、物理性质、多波段测量和文献证据。

当前目录版本为 **v1.1.0**（历史证据快照为 **v1.0.4**），包含 59 个系统、100 条射电观测、7,219 条证据记录和 672 条参考文献。

> 注：已冻结的 v1.0.x–v1.1.0 底层数据表与出版图件保留原有文件名（`rawdog_*`），以维持历史链接与校验和一致。

## 核心文件

| 位置 | 内容 |
| --- | --- |
| [README.md](README.md) | 项目概览、公开入口、投稿与引用方式 |
| [index.html](index.html) | RWDCat 网站入口（Catalog · Figures · Data & Guide） |
| [assets/js/](assets/js/) | 前端模块化交互代码（坐标锥形检索、筛选、Source Sheet 抽屉、散点图与图件联动） |
| [assets/style.css](assets/style.css) | 网站样式与亮/暗双主题 |
| [data/phase-c-v1/generated/](data/phase-c-v1/generated/) | v1.1.0 主系统表、射电与 X-ray 光度表、采用距离表 |
| [data/phase-b-v1/generated/](data/phase-b-v1/generated/) | v1.1.0 偏振与归一化观测表 |
| [data/v1.0.4/](data/v1.0.4/) | 历史证据快照、文献清单和校验和 |
| [figures/](figures/) | 各版本科学图件及可下载文件（PDF/SVG/PNG） |
| [docs/](docs/) | 用户指南、数据字典、方法说明、版本记录和验证报告 |
| [scripts/](scripts/) | 构建、打包与一致性检查脚本 |

## 本地预览与检查

```sh
npm run dev    # 在 http://127.0.0.1:8000/ 启动本地预览
npm run check  # 检查坐标锥形检索、CSV 导出、逐源 JSON 与页面资源链接
```

## 阅读数据时的约定

- 主表 RA、Dec 使用 FK5/J2000 时分秒/度分秒显示并支持一键复制；同时支持直接在搜索框粘贴坐标进行锥形检索（Cone Search）。完整坐标方法见 [坐标说明](docs/TABLE_COORDINATES_FK5_J2000.md)。
- 轨道周期（`P_orb`）、白矮星自转周期（`P_spin`）、射电复发周期（`P_rec`）与拍频周期分开存储、明确标注，互不混用。
- 实心符号（●）表示白矮星宿主已确认（Established），空心符号（○）表示推断或候选宿主（Inferred / proposed）。
- Gaia CMD 包含 56 个系统，另外三个系统的排除理由见 [CMD 距离采用记录](docs/CMD_REVISION_WEB_R13.md)。

## 公开入口

- 网站 <https://psr-jake.github.io/RWDCat/>
- 仓库 <https://github.com/PSR-Jake/RWDCat>
- [版本记录](docs/RELEASE_NOTES.md)
- [引用信息](README.md#citation)
