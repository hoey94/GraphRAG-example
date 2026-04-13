# GraphRAG MVP（教材 -> 知识图谱网页）

这个最小示例完成三件事：

- ✅ 从教材文本生成图（通过 GraphRAG 抽取实体与关系）
- ✅ 读取 GraphRAG 输出（parquet）
- ✅ 在网页展示知识点图谱（Cytoscape）

## 目录结构

```text
graphrag-mvp/
├── input/
│   ├── sample.txt
│   └── docs/
│       └── sample.txt
├── output/            # GraphRAG 运行后生成 entities.parquet / relationships.parquet
├── build_graph.py     # parquet -> graph.json
├── graph.json         # 前端使用（由脚本生成）
└── index.html         # 前端展示
```

## 1) 准备数据

`input/sample.txt` 示例：

```text
导数是函数变化率的极限。
极限是导数的前置概念。
函数是数学中的基本概念。
```

## 2) 运行 GraphRAG

```bash
graphrag init
mkdir -p input/docs
cp input/sample.txt input/docs/
graphrag index
```

GraphRAG 成功后应有：

- `output/entities.parquet`
- `output/relationships.parquet`

## 3) 转换为前端图数据

```bash
python build_graph.py
```

脚本会生成 `graph.json`。

## 4) 启动前端

```bash
python -m http.server 8000
```

浏览器访问：`http://localhost:8000`

你会看到由节点和连线构成的数学知识图谱（例如“函数 → 极限 → 导数”）。

## 常见问题

- 若 `build_graph.py` 报错找不到 parquet，请先确认 `graphrag index` 已执行完成。
- 如果关系列名不是 `source/target/type`，脚本会自动尝试常见别名（如 `source_id/target_id` 等）。
