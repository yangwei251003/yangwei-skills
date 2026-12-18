#!/usr/bin/env python3
"""Measure prose surface features without treating them as style targets."""

from __future__ import annotations

import argparse
import collections
import json
import re
import statistics
import sys
from pathlib import Path


ANALYZER_VERSION = "1.1.0"


EMOTION_TERMS = (
    "难过",
    "悲伤",
    "痛苦",
    "开心",
    "幸福",
    "愤怒",
    "绝望",
    "孤独",
    "焦虑",
    "害怕",
    "后悔",
    "委屈",
    "崩溃",
    "感动",
    "治愈",
)

INTENSIFIERS = (
    "非常",
    "特别",
    "极其",
    "十分",
    "无比",
    "超级",
    "真的",
    "狠狠",
)

SIMILE_MARKERS = (
    "仿佛",
    "好像",
    "如同",
    "宛如",
    "就像",
    "像是",
    "一样",
)

NUMBER_WITH_UNIT = re.compile(
    r"(?:\d+(?:\.\d+)?|[零一二三四五六七八九十百千万亿两几]+)"
    r"(?:年|月|日|点|分|秒|块|元|美元|人民币|克|千克|公斤|吨|"
    r"天|小时|分钟|个人|人|公里|米|度|次|张|页|支|管|岁|下|遍)"
)

SENTENCE_RE = re.compile(
    r".+?(?:[。！？!?]+|(?<!\b[A-Za-z])(?<!\bMr)(?<!\bMs)(?<!\bDr)"
    r"(?<!\bMrs)(?<!\bProf)\.(?=\s|$)|$)", re.S | re.I
)
VISIBLE_CHAR_RE = re.compile(r"[\u3400-\u9fffA-Za-z0-9]")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Analyze sentence rhythm, punctuation, explicit emotion labels, "
            "intensifiers, concrete numbers, and repeated short sentences."
        )
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="-",
        help="UTF-8 text file, or - to read stdin",
    )
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format",
    )
    parser.add_argument(
        "--repeat-limit",
        type=int,
        default=20,
        help="Maximum visible characters for repeated-sentence reporting",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {ANALYZER_VERSION}",
    )
    return parser.parse_args()


def read_text(path_value: str) -> str:
    if path_value == "-":
        return sys.stdin.read()
    return Path(path_value).read_text(encoding="utf-8")


def split_paragraphs(text: str) -> list[str]:
    blocks = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]
    if len(blocks) == 1:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) >= 3:
            return lines
    return blocks


def split_sentences(text: str) -> list[str]:
    compact = re.sub(r"\s*\n+\s*", " ", text).strip()
    return [match.group(0).strip() for match in SENTENCE_RE.finditer(compact) if match.group(0).strip()]


def visible_length(text: str) -> int:
    return len(VISIBLE_CHAR_RE.findall(text))


def count_terms(text: str, terms: tuple[str, ...]) -> dict[str, int]:
    return {term: text.count(term) for term in terms if text.count(term)}


def rounded_ratio(part: int, whole: int) -> float:
    return round(part / whole, 4) if whole else 0.0


def analyze(text: str, repeat_limit: int) -> dict[str, object]:
    paragraphs = split_paragraphs(text)
    indexed = [(n, s) for n, p in enumerate(paragraphs, 1) for s in split_sentences(p)]
    sentences = [s for _, s in indexed]
    lengths = [visible_length(sentence) for sentence in sentences]
    visible_chars = visible_length(text)

    short_counter = collections.Counter(
        sentence
        for sentence, length in zip(sentences, lengths)
        if 0 < length <= repeat_limit
    )
    contexts = collections.defaultdict(list)
    for i, (paragraph, sentence) in enumerate(indexed):
        if short_counter[sentence] > 1:
            contexts[sentence].append({"paragraph": paragraph,
                "previous": sentences[i-1] if i else "",
                "next": sentences[i+1] if i+1 < len(sentences) else ""})
    repeated = [
        {"sentence": sentence, "count": count, "occurrences": contexts[sentence]}
        for sentence, count in short_counter.most_common()
        if count > 1
    ]

    punctuation = {
        mark: text.count(mark)
        for mark in ("，", "。", "！", "？", "；", "：", "…", "!", "?")
    }

    numeric_paragraphs = sum(bool(NUMBER_WITH_UNIT.search(paragraph)) for paragraph in paragraphs)
    emotion_terms = count_terms(text, EMOTION_TERMS)
    intensifiers = count_terms(text, INTENSIFIERS)
    simile_markers = count_terms(text, SIMILE_MARKERS)

    diagnostics: list[str] = []
    if not text.strip():
        diagnostics.append("文本为空。")
    if sum(emotion_terms.values()) >= max(3, visible_chars / 500):
        diagnostics.append(
            "显性情绪词较密；检查其中哪些是必要事实，哪些可以交给动作、物件或对白。"
        )
    if sum(intensifiers.values()) >= max(3, visible_chars / 600):
        diagnostics.append(
            "程度副词较密；删除不能增加事实或关系变化的词。"
        )
    exclamations = punctuation["！"] + punctuation["!"]
    if visible_chars and exclamations / visible_chars * 1000 > 3:
        diagnostics.append(
            "感叹号密度较高；检查是否在用标点代替场景证据。"
        )
    if len(lengths) >= 8:
        stdev = statistics.pstdev(lengths)
        if rounded_ratio(sum(length <= 12 for length in lengths), len(lengths)) > 0.85 and stdev < 6:
            diagnostics.append(
                "短句高度集中且变化较小；检查是否出现机械分行。"
            )
    if repeated:
        diagnostics.append(
            "存在重复短句；判断它们是在推进母题，还是只是在模仿口头节奏。"
        )
    if paragraphs and numeric_paragraphs / len(paragraphs) > 0.45:
        diagnostics.append(
            "具体数字覆盖较高；确认每个数字都来自材料并承担信息，而非为风格造数。"
        )
    if simile_markers and sum(simile_markers.values()) > max(3, len(sentences) / 8):
        diagnostics.append(
            "明喻标记较密；检查是否存在多个互不兼容的源域。"
        )
    if not diagnostics:
        diagnostics.append(
            "未发现明显表层失衡；仍需人工检查事实、映射关系、潜台词与原创性。"
        )

    return {
        "analyzer_version": ANALYZER_VERSION,
        "visible_characters": visible_chars,
        "paragraphs": len(paragraphs),
        "sentences": len(sentences),
        "sentence_length": {
            "mean": round(statistics.mean(lengths), 2) if lengths else 0.0,
            "median": round(statistics.median(lengths), 2) if lengths else 0.0,
            "standard_deviation": round(statistics.pstdev(lengths), 2) if len(lengths) > 1 else 0.0,
            "min": min(lengths) if lengths else 0,
            "max": max(lengths) if lengths else 0,
            "ratio_le_12": rounded_ratio(sum(length <= 12 for length in lengths), len(lengths)),
            "ratio_le_20": rounded_ratio(sum(length <= 20 for length in lengths), len(lengths)),
        },
        "punctuation": punctuation,
        "paragraphs_with_concrete_number_and_unit": numeric_paragraphs,
        "explicit_emotion_terms": emotion_terms,
        "intensifiers": intensifiers,
        "simile_markers": simile_markers,
        "repeated_short_sentences": repeated,
        "diagnostics": diagnostics,
        "warning": (
            "这些统计是诊断信号，不是审美评分或作者指纹。"
            "不要为接近任何样本文本而追逐数值。"
        ),
    }


def render_markdown(result: dict[str, object]) -> str:
    length = result["sentence_length"]
    assert isinstance(length, dict)
    lines = [
        "# 文本表层诊断",
        "",
        "这些统计是诊断信号，不是作者指纹或模仿目标。",
        f"分析器版本：{result['analyzer_version']}",
        "",
        "| 指标 | 数值 |",
        "|---|---:|",
        f"| 可见字符 | {result['visible_characters']} |",
        f"| 段落 | {result['paragraphs']} |",
        f"| 句子 | {result['sentences']} |",
        f"| 平均句长 | {length['mean']} |",
        f"| 句长中位数 | {length['median']} |",
        f"| 句长标准差 | {length['standard_deviation']} |",
        f"| 不超过12字的句子占比 | {length['ratio_le_12']:.2%} |",
        f"| 不超过20字的句子占比 | {length['ratio_le_20']:.2%} |",
        f"| 含具体数字与单位的段落 | {result['paragraphs_with_concrete_number_and_unit']} |",
        "",
        "## 诊断提示",
        "",
    ]
    lines.extend(f"- {item}" for item in result["diagnostics"])

    repeated = result["repeated_short_sentences"]
    assert isinstance(repeated, list)
    if repeated:
        lines.extend(["", "## 重复短句", ""])
        for item in repeated:
            lines.append(f"- {item['count']} 次 · {item['sentence']}")
            for hit in item["occurrences"]:
                lines.append(f"  - 第 {hit['paragraph']} 段 · {hit['previous']} 【{item['sentence']}】 {hit['next']}")

    for heading, key in (
        ("显性情绪词", "explicit_emotion_terms"),
        ("程度副词", "intensifiers"),
        ("明喻标记", "simile_markers"),
    ):
        values = result[key]
        assert isinstance(values, dict)
        if values:
            lines.extend(["", f"## {heading}", ""])
            lines.extend(f"- {term}: {count}" for term, count in values.items())

    return "\n".join(lines) + "\n"


def main() -> int:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    args = parse_args()
    try:
        text = read_text(args.path)
    except (OSError, UnicodeError) as exc:
        print(f"读取文本失败：{exc}", file=sys.stderr)
        return 2

    result = analyze(text, args.repeat_limit)
    if args.format == "markdown":
        sys.stdout.write(render_markdown(result))
    else:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
