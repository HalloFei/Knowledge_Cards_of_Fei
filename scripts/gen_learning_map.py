#!/usr/bin/env python
"""Generate Maps/learning-map.drawio -- two hand-curated pages:

  page 1  "演化主线"     : 8 eras, each starting from the previous era's failure point
  page 2  "训练-推理流水线": the actual pipeline, where data enters and where cost explodes

Both are editorial layouts, not auto-generated from the relation graph: the teaching order
is a human choice. Node names align with Terms/ cards; relation vocabulary lives in
Maps/SPEC.md.

Run: python scripts/gen_learning_map.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Maps" / "learning-map.drawio"

CANVAS_W = 1800
BAND_X = 40
BAND_W = 1720
BAND_H = 116
GAP = 46
TOP = 122
CHIP_X0 = 372
CHIP_GAP = 16
CHIP_H = 52

ERAS = [
    {"key": "e1", "title": "① 1990s-2012", "sub": "统计学习 / 特征工程",
     "trigger": "起点：没有神经化表示，特征全靠人设计", "color": "#64748b", "tint": "#f1f5f9",
     "chips": ["手工特征 + 线性模型", "n-gram 语言模型", "TF-IDF / BM25"]},
    {"key": "e2", "title": "② 2013-2014", "sub": "分布式表示",
     "trigger": "上一代失效：稀疏、维度灾难、n 元窗口没有长程记忆", "color": "#0e7490", "tint": "#ecfeff",
     "chips": ["word2vec 词向量", "RNN / LSTM 神经语言模型"]},
    {"key": "e3", "title": "③ 2014-2017", "sub": "注意力与 Transformer",
     "trigger": "上一代失效：定长上下文向量成瓶颈，循环结构串行、长程仍衰减", "color": "#1d4ed8", "tint": "#eff6ff",
     "chips": ["seq2seq + Attention", "Transformer 全注意力"]},
    {"key": "e4", "title": "④ 2018-2020", "sub": "预训练范式",
     "trigger": "上一代失效：结构够强了，但没有标签数据可用、没有统一目标", "color": "#7c3aed", "tint": "#f5f3ff",
     "chips": ["MLM 掩码语言模型 (BERT)", "CLM 自回归语言模型 (GPT)", "Encoder-Decoder (T5)"]},
    {"key": "e5", "title": "⑤ 2020-2022", "sub": "规模化",
     "trigger": "上一代失效：目标定了但能力不够；参数变大后出现涌现", "color": "#b45309", "tint": "#fffbeb",
     "chips": ["Scaling Law + 涌现", "In-Context Learning", "RLHF + PPO 对齐"]},
    {"key": "e6", "title": "⑥ 2022-2024", "sub": "后训练与对齐",
     "trigger": "上一代失效：能力强不等于听话；RLHF 要奖励模型 + 在线 RL，贵且不稳", "color": "#be123c", "tint": "#fff1f2",
     "chips": ["SFT 指令微调", "DPO / IPO / KTO", "LoRA / PEFT", "RLVR 可验证奖励"]},
    {"key": "e7", "title": "⑦ 2022-2024", "sub": "推理与部署",
     "trigger": "上一代失效：对齐做完了，成本转到推理——显存、延迟、知识截止", "color": "#0f766e", "tint": "#f0fdfa",
     "chips": ["PTQ / QAT 量化", "投机解码 + KV-Cache", "RAG 检索增强"]},
    {"key": "e8", "title": "⑧ 2023- 至今", "sub": "推理时计算与 Agent",
     "trigger": "上一代失效：单次前向不足以多步推理，模型不能访问外部世界、不能行动", "color": "#4d7c0f", "tint": "#f7fee7",
     "chips": ["CoT / ToT / Self-Consistency", "工具调用 MCP / RPC", "规划 MCTS / HTN / GOAP", "VLM / VLA"]},
]

STAGES = [
    ("数据采集与清洗", "决定能力天花板", "人力、合规、去重", "#64748b", "#f1f5f9"),
    ("Tokenizer", "决定序列长度与词表", "一次性，但影响全局", "#0e7490", "#ecfeff"),
    ("预训练 (CLM)", "吃掉 95% 以上算力", "GPU 周数，几乎不可逆", "#1d4ed8", "#eff6ff"),
    ("SFT 指令微调", "把能力变成可用助手", "数据质量 > 数量", "#7c3aed", "#f5f3ff"),
    ("偏好对齐 RLHF/DPO", "让输出符合人类偏好", "不稳、易 reward hack", "#be123c", "#fff1f2"),
    ("评测与回归", "没评测就没有迭代方向", "基准污染、过拟合", "#b45309", "#fffbeb"),
    ("部署与服务", "推理成本在这里爆发", "显存、延迟、吞吐", "#0f766e", "#f0fdfa"),
]
FLOWS = ["原始文本", "token 序列", "基座模型", "指令-回答对", "偏好对 / 指标", "上线流量"]


def text_width(text, size=12):
    w = 0.0
    for ch in text:
        w += size * 1.08 if ord(ch) > 0x2e80 else size * 0.58
    return w


def cell(cid, value, style, x, y, w, h, parent="1"):
    return (
        '<mxCell id="' + cid + '" value="' + escape(value, {'"': '&quot;'}) + '" style="' + style +
        '" vertex="1" parent="' + parent + '"><mxGeometry x="' + str(x) + '" y="' + str(y) +
        '" width="' + str(w) + '" height="' + str(h) + '" as="geometry"/></mxCell>'
    )


def edge(cid, src, dst, style, label="", points=None):
    geo = '<mxGeometry relative="1" as="geometry">'
    if points:
        geo += '<Array as="points">' + "".join(
            '<mxPoint x="' + str(px) + '" y="' + str(py) + '"/>' for px, py in points) + '</Array>'
    geo += '</mxGeometry>'
    return (
        '<mxCell id="' + cid + '" value="' + escape(label, {'"': '&quot;'}) + '" style="' + style +
        '" edge="1" parent="1" source="' + src + '" target="' + dst + '">' + geo + '</mxCell>'
    )


def page_evolution():
    cells = []
    y = TOP
    positions = []
    for era in ERAS:
        positions.append((era, y))
        y += BAND_H + GAP
    total_h = y - GAP + 70

    cells.append(cell("title", "LLM / Agent 训练方法演化图",
                      "text;html=1;align=left;verticalAlign=middle;fontSize=26;fontStyle=1;fontColor=#0f172a;",
                      42, 26, 900, 38))
    cells.append(cell("subtitle",
                      "每一层都回答上一层的失效点。左侧虚线是时间脊：方法被换掉的原因，写在下一层的开头。",
                      "text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#64748b;fontStyle=2;",
                      42, 64, 1400, 26))

    for era, by in positions:
        cells.append(cell("band-" + era["key"], "",
                          "rounded=1;arcSize=6;html=1;fillColor=" + era["tint"] + ";strokeColor=" + era["color"] +
                          ";strokeWidth=1;strokeOpacity=30;", BAND_X, by, BAND_W, BAND_H))
        cells.append(cell("hdr-" + era["key"],
                          "<b>" + era["title"] + "</b><br><font style='font-size:11px;color:" + era["color"] + "'>" +
                          era["sub"] + "</font>",
                          "text;html=1;align=left;verticalAlign=middle;spacingLeft=2;fontSize=14;fontColor=#0f172a;",
                          BAND_X + 14, by + 8, 300, 44))
        cells.append(cell("trg-" + era["key"], "↓ " + era["trigger"],
                          "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacingLeft=2;fontSize=11;"
                          "fontColor=#475569;fontStyle=2;", BAND_X + 14, by + 54, 296, 44))
        x = CHIP_X0
        for i, label in enumerate(era["chips"]):
            w = max(140.0, text_width(label) + 30)
            cells.append(cell("chip-" + era["key"] + "-" + str(i), label,
                              "rounded=1;arcSize=22;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=" +
                              era["color"] + ";strokeWidth=1.6;fontSize=12;fontColor=#0f172a;spacingLeft=6;spacingRight=6;",
                              round(x, 1), by + 26, round(w, 1), CHIP_H))
            x += w + CHIP_GAP

    for (a, _), (b, _) in zip(positions, positions[1:]):
        cells.append(edge("spine-" + a["key"] + "-" + b["key"], "hdr-" + a["key"], "hdr-" + b["key"],
                          "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endSize=6;"
                          "strokeColor=#94a3b8;strokeWidth=1.5;dashed=1;exitX=0.04;exitY=1;entryX=0.04;entryY=0;"))

    cells.append(cell("footer",
                      "手工策展：顺序与失效点是人的判断，不是自动布局结果。节点命名对齐 Terms/ 术语卡，关系词表见 Maps/SPEC.md。",
                      "text;html=1;align=left;verticalAlign=middle;fontSize=10;fontColor=#94a3b8;",
                      42, total_h - 30, 1400, 20))
    return cells, CANVAS_W, total_h


def page_pipeline():
    cells = []
    W, H = 1800, 600
    bw, gap, y0 = 190, 58, 150
    x0 = (W - (len(STAGES) * bw + (len(STAGES) - 1) * gap)) / 2.0

    cells.append(cell("p-title", "训练与推理流水线",
                      "text;html=1;align=left;verticalAlign=middle;fontSize=26;fontStyle=1;fontColor=#0f172a;",
                      60, 26, 900, 38))
    cells.append(cell("p-sub",
                      "数据从左进入，成本在右爆发。实线箭头是数据形态，虚线回流是这套流水线唯一能自我改进的环节。",
                      "text;html=1;align=left;verticalAlign=middle;fontSize=12;fontColor=#64748b;fontStyle=2;",
                      60, 64, 1400, 26))

    centers = []
    for i, (name, role, cost, color, tint) in enumerate(STAGES):
        x = x0 + i * (bw + gap)
        centers.append(x + bw / 2.0)
        value = ("<b>" + name + "</b><br><font style='font-size:11px;color:#334155'>" + role +
                 "</font><br><font style='font-size:10px;color:" + color + "'>▲ " + cost + "</font>")
        cells.append(cell("st-" + str(i), value,
                          "rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor=" + tint + ";strokeColor=" + color +
                          ";strokeWidth=1.6;fontSize=13;fontColor=#0f172a;spacingLeft=8;spacingRight=8;",
                          x, y0, bw, 100))
        if i < len(FLOWS):
            cells.append(edge("flow-" + str(i), "st-" + str(i), "st-" + str(i + 1),
                              "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endSize=5;strokeColor=#94a3b8;"
                              "strokeWidth=1.4;fontSize=10;fontColor=#64748b;labelBackgroundColor=#ffffff;", FLOWS[i]))

    cells.append(edge("fb", "st-6", "st-0",
                      "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endSize=5;strokeColor=#be123c;"
                      "strokeWidth=1.6;dashed=1;fontSize=11;fontColor=#be123c;labelBackgroundColor=#ffffff;"
                      "exitX=0.5;exitY=1;entryX=0.5;entryY=1;",
                      "线上失败样本回流成训练数据（唯一能自我改进的环节）",
                      [(int(centers[6]), y0 + 232), (int(centers[0]), y0 + 232)]))

    cells.append(cell("it", "<b>推理时增强</b> &nbsp; RAG 检索 · 工具调用 MCP · CoT / ToT · 规划与搜索",
                      "rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor=#f8fafc;strokeColor=#94a3b8;strokeWidth=1.2;"
                      "fontSize=12;fontColor=#334155;", x0 + 4 * (bw + gap), y0 + 290, 3.15 * bw, 56))
    cells.append(edge("it-e", "st-6", "it",
                      "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endSize=5;strokeColor=#94a3b8;"
                      "strokeWidth=1.2;dashed=1;fontSize=10;fontColor=#64748b;labelBackgroundColor=#ffffff;"
                      "exitX=0.5;exitY=1;entryX=0.5;entryY=0;", "模型不动，外部补能力"))

    cells.append(cell("p-foot",
                      "预训练 / 对齐 / 部署三段成本量级差几个数量级：预训练烧算力，对齐烧数据与稳定性，推理烧显存与延迟。"
                      "判断一个方法值时，先问它作用在哪一段。",
                      "text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;fontSize=11;fontColor=#64748b;",
                      60, 520, 1500, 40))
    return cells, W, H


def diagram(name, cells, w, h, page_id):
    return (
        '<diagram id="' + page_id + '" name="' + name + '">'
        '<mxGraphModel dx="1600" dy="1000" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" '
        'arrows="1" fold="1" page="1" pageScale="1" pageWidth="' + str(int(w)) + '" pageHeight="' + str(int(h)) + '" '
        'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>' +
        "".join(cells) + '</root></mxGraphModel></diagram>'
    )


def main():
    pages = []
    cells, w, h = page_evolution()
    pages.append(diagram("演化主线", cells, w, h, "evolution"))
    cells, w, h = page_pipeline()
    pages.append(diagram("训练-推理流水线", cells, w, h, "pipeline"))
    xml = ('<mxfile host="app.diagrams.net" type="device">' + "".join(pages) + '</mxfile>')
    OUT.write_text(xml, encoding="utf-8")
    print("wrote " + str(OUT) + " (" + str(len(xml)) + " bytes, 2 pages)")


if __name__ == "__main__":
    main()
