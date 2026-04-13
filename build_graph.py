import json
from pathlib import Path

import pandas as pd


OUTPUT_DIR = Path("output")
ENTITIES_PATH = OUTPUT_DIR / "entities.parquet"
RELATIONSHIPS_PATH = OUTPUT_DIR / "relationships.parquet"
GRAPH_JSON_PATH = Path("graph.json")


def _find_column(df: pd.DataFrame, candidates: list[str], kind: str) -> str:
    """Return the first matching column name from candidates."""
    columns = set(df.columns)
    for col in candidates:
        if col in columns:
            return col
    raise KeyError(f"未找到{kind}列，可用列: {sorted(columns)}")


def build_graph() -> dict:
    if not ENTITIES_PATH.exists() or not RELATIONSHIPS_PATH.exists():
        raise FileNotFoundError(
            "未找到 GraphRAG 输出文件。请先运行 `graphrag index` 生成 output/entities.parquet 和 output/relationships.parquet"
        )

    entities = pd.read_parquet(ENTITIES_PATH)
    relations = pd.read_parquet(RELATIONSHIPS_PATH)

    entity_name_col = _find_column(entities, ["name", "title", "entity"], "实体名称")
    source_col = _find_column(relations, ["source", "source_id", "from", "src"], "关系源")
    target_col = _find_column(relations, ["target", "target_id", "to", "dst"], "关系目标")
    rel_type_col = next((c for c in ["type", "relationship", "description", "label"] if c in relations.columns), None)

    nodes = []
    seen_ids = set()
    for _, row in entities.iterrows():
        node_id = str(row[entity_name_col]).strip()
        if not node_id or node_id in seen_ids:
            continue
        seen_ids.add(node_id)
        nodes.append({"id": node_id, "label": node_id})

    edges = []
    for _, row in relations.iterrows():
        source = str(row[source_col]).strip()
        target = str(row[target_col]).strip()
        if not source or not target:
            continue
        edge = {"source": source, "target": target, "label": ""}
        if rel_type_col is not None and pd.notna(row[rel_type_col]):
            edge["label"] = str(row[rel_type_col])
        edges.append(edge)

    return {"nodes": nodes, "edges": edges}


def main() -> None:
    graph = build_graph()
    with GRAPH_JSON_PATH.open("w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)
    print(f"✅ {GRAPH_JSON_PATH} 已生成，节点 {len(graph['nodes'])} 个，边 {len(graph['edges'])} 条")


if __name__ == "__main__":
    main()
