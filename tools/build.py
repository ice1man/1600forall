"""Build data/questions.json from the math templates and the hand-written R&W bank.

Run:  python3 tools/build.py
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import math_gen  # noqa: E402
import math_written  # noqa: E402
import rw_conventions  # noqa: E402
import rw_expression  # noqa: E402
import rw_craft  # noqa: E402
import rw_info  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED = 1600

PREFIX = {
    "Algebra": "ALG", "Advanced Math": "ADV", "Problem-Solving and Data Analysis": "PSD",
    "Geometry and Trigonometry": "GEO", "Craft and Structure": "CAS", "Information and Ideas": "INI",
    "Standard English Conventions": "SEC", "Expression of Ideas": "EOI",
}


def validate(q):
    assert q["section"] in ("math", "rw")
    assert q["difficulty"] in (1, 2, 3)
    if q["type"] == "mc":
        assert len(q["choices"]) == 4, q
        assert len(set(q["choices"])) == 4, q
        assert 0 <= q["answer"] < 4, q
    else:
        a = q["answer"]
        assert isinstance(a, str) and a, q
        if "/" in a:
            n, d = a.split("/")
            int(n), int(d)
        else:
            float(a)


def main():
    rng = random.Random(SEED)
    questions, seen = [], set()

    for fn, count in math_gen.TEMPLATES.items():
        made, tries = 0, 0
        while made < count and tries < count * 60:
            tries += 1
            q = fn(rng)
            if q["prompt"] in seen:
                continue
            seen.add(q["prompt"])
            questions.append(q)
            made += 1
        if made < count:
            print(f"warning: {fn.__name__} made only {made}/{count}")

    written = math_written.ITEMS + rw_conventions.ITEMS + rw_expression.ITEMS + rw_craft.ITEMS + rw_info.ITEMS
    for q in written:
        if q["type"] == "mc":
            correct = q["choices"][q["answer"]]
            rng.shuffle(q["choices"])
            q["answer"] = q["choices"].index(correct)
        key = (q.get("passage") or "") + q["prompt"]
        assert key not in seen, f"duplicate: {key[:80]}"
        seen.add(key)
        questions.append(q)

    counters = {}
    for q in questions:
        validate(q)
        p = PREFIX[q["domain"]]
        counters[p] = counters.get(p, 0) + 1
        q["id"] = f"{p}-{counters[p]:03d}"

    out = ROOT / "data" / "questions.json"
    out.parent.mkdir(exist_ok=True)
    order = ["id", "section", "domain", "skill", "difficulty", "type", "passage", "prompt", "choices", "answer", "explanation"]
    data = [{k: q[k] for k in order if k in q} for q in questions]
    out.write_text(json.dumps({"version": 1, "count": len(data), "questions": data}, ensure_ascii=False, separators=(",", ":")))

    by = {}
    for q in data:
        by.setdefault((q["section"], q["domain"]), 0)
        by[(q["section"], q["domain"])] += 1
    for k, v in sorted(by.items()):
        print(f"{k[0]:5} {k[1]:40} {v}")
    print("total", len(data))


if __name__ == "__main__":
    main()
