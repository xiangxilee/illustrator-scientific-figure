"""Create, search and review a local figure dossier. No model or image service needed."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

LIMITS = dict(science=30, visual=25, publication=20, completeness=15, editable=10)
ANALYSIS = "style composition lines colors geometry typography annotation hierarchy strengths limits reuse".split()


def empty(keys):
    return dict.fromkeys(keys, "")


def reference():
    return dict(
        **empty(
            "title authors journal year doi figure url image_source access license".split()
        ),
        viewed=False,
        analysis=empty(ANALYSIS),
    )


def template(mode):
    return dict(
        version=2,
        mode=mode,
        task=empty("object purpose kind audience constraints".split()),
        research=dict(queries=[], limitation="", references=[]),
        evidence=[],
        design=dict(
            style="",
            colors={},
            lines_pt={},
            layout="",
            typography="",
            hierarchy="",
            width_mm=None,
        ),
        options=[],
        fixed_layout="",
        selected="",
        reason="",
        review=dict(
            science="pending",
            basis="",
            views=empty(["whole", "detail", "print"]),
            corrections=[],
            limits=[],
            scores=dict.fromkeys(LIMITS),
            reasons=empty(LIMITS),
        ),
        rules=[],
    )


def candidates(query, count):
    params = urlencode(
        {"query.title": query, "rows": count, "filter": "type:journal-article"}
    )
    req = Request(
        "https://api.crossref.org/works?" + params,
        headers={"User-Agent": "IllustratorScientificFigure/2.0"},
    )
    with urlopen(req, timeout=25) as resp:
        items = json.load(resp)["message"]["items"]
    result = []
    for item in items:
        entry = reference()
        authors = [
            a.get("name") or " ".join([a.get("given", ""), a.get("family", "")]).strip()
            for a in item.get("author", [])
        ]
        entry.update(
            title=next(iter(item.get("title", [])), ""),
            authors=", ".join(authors),
            journal=next(iter(item.get("container-title", [])), ""),
            doi=item.get("DOI", ""),
            url=item.get("URL", ""),
            year=item.get("published", {}).get("date-parts", [[""]])[0][0],
            access="metadata only",
        )
        result.append(entry)
    return dict(query=query, provider="Crossref", candidates=result)


def review(data):
    mode, research, qa = data["mode"], data["research"], data["review"]
    if mode not in ("create", "redesign", "optimize", "edit"):
        raise ValueError("Unknown task mode")
    issues, report, seen = [], ["# " + data["task"]["object"], "模式 " + mode], set()

    def section(title, values):
        report.extend(["", "## " + title, ""])
        for key, value in values.items():
            if not value or (isinstance(value, str) and not value.strip()):
                issues.append(f"{title} / {key}")
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False)
            report.append(f"- **{key}**　{value}")

    fields = template(mode)
    section("目标", {k: data["task"].get(k) for k in fields["task"]})
    creative = mode in ("create", "redesign")
    if creative:
        if research["queries"] or not research["limitation"]:
            section("调研", {"queries": research["queries"]})
    for r in research["references"]:
        if r.get("viewed") is not True:
            report.append("- 未阅图，仅供追溯　" + r.get("title", ""))
            continue
        identity = (
            (r.get("doi") or r["url"]).strip().lower(),
            r["figure"].strip().lower(),
        )
        if (
            identity in seen
            or not all(identity)
            or r["access"].strip().lower() == "metadata only"
        ):
            issues.append("参考图重复或未确认访问状态")
            continue
        seen.add(identity)
        section(
            "参考图 " + str(len(seen)),
            {
                k: r.get(k)
                for k in reference()
                if k not in ("analysis", "viewed", "doi")
            },
        )
        report.append("- DOI　" + (r.get("doi") or "未确认"))
        section(
            "读图记录 " + str(len(seen)), {k: r["analysis"].get(k) for k in ANALYSIS}
        )
    if creative and len(seen) < 3 and not research["limitation"]:
        issues.append("已阅不足三图，记录原因")
    report.append("已阅并去重 " + str(len(seen)) + " 图。" + research["limitation"])
    if not data["evidence"]:
        issues.append("缺少依据")
    for entry in data["evidence"]:
        if entry["class"] not in ("fact", "derived", "schematic", "unknown"):
            raise ValueError("Invalid evidence class")
        section(
            "依据", {k: entry.get(k) for k in ("class", "claim", "basis", "treatment")}
        )
    if creative or mode == "optimize":
        section("设计规范", {k: data["design"].get(k) for k in fields["design"]})
        w = data["design"]["width_mm"]
        if type(w) not in (int, float) or not 0 < w < float("inf"):
            issues.append("成品宽度必须是正数")
    if creative:
        choices = set()
        for item in data["options"]:
            section("构图比较", {k: item.get(k) for k in ("id", "concept", "tradeoff")})
            choices.add(item["id"])
        if data.get("fixed_layout"):
            section("指定构图", {"basis": data["fixed_layout"]})
        elif len(choices) < 2 or data["selected"] not in choices:
            issues.append("构图方案或选择无效")
        section("选择", {"selected": data["selected"], "reason": data["reason"]})
    section("科学核对", {"science": qa["science"], "basis": qa["basis"]})
    section("视觉复核", {k: qa["views"].get(k) for k in ("whole", "detail", "print")})
    for title, key in [("修订记录", "corrections"), ("已知限制", "limits")]:
        report.extend(["", "### " + title, ""])
        report.extend("- " + item for item in qa[key] or ["无记录"])
    if qa["science"] != "pass":
        issues.append("科学核对未通过")
    report.extend(["", "## 内部评价", ""])
    for key, limit in LIMITS.items():
        score = qa["scores"].get(key)
        if (
            type(score) is not int
            or not 0 <= score <= limit
            or not qa["reasons"].get(key)
        ):
            issues.append("评分或理由缺失 " + key)
        report.append(f"- {key}　{score}/{limit}　{qa['reasons'].get(key, '')}")
    for rule in data["rules"]:
        if rule["status"] not in ("experimental", "project", "verified"):
            raise ValueError("Invalid rule status")
        if rule["status"] == "verified" and (
            not rule.get("proof")
            or qa["science"] != "pass"
            or not all(qa["views"].values())
        ):
            issues.append("经验缺少复核证据")
        section(
            "经验 · " + rule["status"], {"rule": rule["rule"], "scope": rule["scope"]}
        )
        report.append("- 验证记录　" + str(rule.get("proof", "")))
    report.extend(["", "## 结果", ""])
    if issues:
        report.append("暂不汇总评分。待补项为 " + "、".join(issues))
    else:
        total = sum(qa["scores"][k] for k in LIMITS)
        level = (
            "达到内部预期"
            if total >= 90
            else "少量优化"
            if total >= 80
            else "需要改进"
            if total >= 70
            else "重新审查"
        )
        report.append(
            f"内部自评 {total}/100，{level}。仅核对记录完整性，期刊要求另核。"
        )
    return "\n".join(report) + "\n", issues


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    init = sub.add_parser("init")
    init.add_argument("mode", choices=["create", "redesign", "optimize", "edit"])
    search = sub.add_parser("search")
    search.add_argument("query")
    search.add_argument("--count", type=int, choices=range(1, 26), default=8)
    report = sub.add_parser("report")
    report.add_argument("record", type=Path)
    for parser in (init, search, report):
        parser.add_argument("out", type=Path)
    args = ap.parse_args()
    if args.out.exists():
        ap.error("Choose a new output file")
    issues = []
    if args.action == "report":
        result, issues = review(json.loads(args.record.read_text("utf-8-sig")))
    else:
        data = (
            template(args.mode)
            if args.action == "init"
            else candidates(args.query, args.count)
        )
        result = json.dumps(data, indent=2, ensure_ascii=False)
    with args.out.open("x", encoding="utf8") as out:
        out.write(result)
    if issues:
        print(*issues, sep="\n")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
