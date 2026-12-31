# 数据集说明

本项目使用豆瓣电影的三张核心 CSV 数据表，合计约 78 MB（约 3 万余部电影）。由于文件体积较大且涉及第三方数据版权，原始数据未随代码仓库发布。

## 文件与字段

### `data/movies.csv`（电影信息）
`id, name, year, rating, ratingsum, img, tags, summary, genre, country`

- `tags` 为字符串形式的 Python 列表，如 `['周星驰', '喜剧', '香港']`，读取后用 `ast.literal_eval` 解析；
- `ratingsum` 为评分人数，分析时做 `np.log1p` 对数变换。

### `data/person.csv`（影人信息）
`id, name, img, sex, birthday, birthplace, summary`

### `data/relationships.csv`（电影—影人关系）
`movie_id, person_id, role`（`role` 包括 `actor`、`director` 等）

## 运行前准备

1. 将三张 CSV 放入本目录（`data/`）；
2. 运行 `analyse.py` 完成清洗与探索性分析，并按聚类逻辑生成 `movies_with_clusters.csv`（含 `cluster_label` 列，放在仓库根目录）；
3. 在项目根目录执行 `streamlit run app_v6.py`。

> 若只需查看分析结论与可视化结果，可直接阅读 [`../report/`](../report/) 中的课程报告 PDF 与 [`../figures/`](../figures/) 中的图表。
