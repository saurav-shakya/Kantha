"""Write the benchmark tables into the READMEs of this repository.

    python benchmarks/render_results.py

Reads ``web/bench/results.json`` (made by ``voicemodel.bench.publish``) and
replaces the text between ``<!-- results:start -->`` and ``<!-- results:end -->``
(the summary table) and between ``<!-- details:start -->`` and
``<!-- details:end -->`` (the detailed comparison) in each file that has them.
The model card in the model repository (``hf/model/README.md``) carries the
summary table: paste the printed table there when it changes.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent
FILES = ["README.md", "benchmarks/README.md"]
BUCKETS = {"hi": "Hindi", "hinglish_roman": "Hinglish (Roman)", "hinglish_mixed": "Hinglish (mixed)",
           "en_in": "Indian English"}
OURS, PREVIOUS = "ours_70m", "ours"     # the model compared head to head, and the one it replaces


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.0f}%"


def num(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.2f}"


def speed(rtf: float | None) -> str:
    return "n/a" if rtf is None else (f"{1 / rtf:.1f}x faster" if rtf <= 1 else f"{rtf:.1f}x slower")


def name(s: dict) -> str:
    return f"**{s['name']}**" if s["id"].startswith("ours") else s["name"]


def voice_label(voice: str) -> str:
    """seen_hi_female -> 'trained: hi female', unseen_en_speaker -> 'new: en speaker'."""
    kind, rest = voice.split("_", 1)
    return ("trained: " if kind == "seen" else "new: ") + rest.replace("_", " ")


def rows(header: list[str], body: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in body])


def summary_table(systems: list[dict]) -> str:
    header = ["Model", "Size", *BUCKETS.values(), "Similarity: trained voices", "Similarity: new voices",
              "Speed vs real time, 4 CPU cores"]
    return rows(header, [[name(s), s.get("size", ""), *(pct(s["summary"][f"cer_{b}"]) for b in BUCKETS),
                          num(s["summary"]["sim_seen"]), num(s["summary"]["sim_unseen"]), speed(s["summary"].get("rtf"))]
                         for s in systems])


def head_to_head(clips: list[dict], a: str, b: str) -> tuple[int, int, int]:
    """Sentences where ``a`` had fewer / about the same (within one point) / more character errors than ``b``."""
    better = tie = worse = 0
    for clip in clips:
        x, y = clip["scores"][a]["cer"], clip["scores"][b]["cer"]
        if x is None or y is None:
            continue
        if abs(x - y) <= 0.01:
            tie += 1
        elif x < y:
            better += 1
        else:
            worse += 1
    return better, tie, worse


def details(systems: list[dict], clips: list[dict]) -> str:
    by_id = {s["id"]: s for s in systems}
    parts = ["**Words heard wrong** (word error rate, lower is better). Stricter than the character rate: "
             "one wrong letter makes the whole word wrong.\n",
             rows(["Model", *BUCKETS.values(), "All 40 sentences (characters)", "Licence", "Clips published"],
                  [[name(s), *(pct(s["summary"][f"wer_{b}"]) for b in BUCKETS), pct(s["summary"]["cer_all"]),
                    s.get("licence", ""), "yes" if s.get("has_audio") else "no (licence)"] for s in systems])]

    voices = sorted({c["voice"] for c in clips}, key=lambda v: (not v.startswith("seen"), v))
    body = []
    for s in systems:
        sims = [[x for c in clips if c["voice"] == v and (x := c["scores"][s["id"]]["sim"]) is not None] for v in voices]
        body.append([name(s), *(num(mean(x)) if x else "n/a" for x in sims)])
    parts += ["\n**Voice similarity per reference voice** (higher is better; 10 sentences each).\n",
              rows(["Model", *map(voice_label, voices)], body)]

    if OURS in by_id:
        body = [[s["name"], *map(str, head_to_head(clips, OURS, s["id"]))] for s in systems if s["id"] != OURS]
        parts += [f"\n**Sentence by sentence**: on how many of the 40 sentences {by_id[OURS]['name']} was heard "
                  "with fewer character errors than each other model (a tie is within one percentage point).\n",
                  rows([f"{by_id[OURS]['name']} against", "Fewer errors", "Tie", "More errors"], body)]

    if OURS in by_id and PREVIOUS in by_id:
        new, old = by_id[OURS]["summary"], by_id[PREVIOUS]["summary"]
        body = [[f"Character errors, {label}", pct(old[f"cer_{b}"]), pct(new[f"cer_{b}"]),
                 f"{100 * (new[f'cer_{b}'] - old[f'cer_{b}']):+.0f} points"] for b, label in BUCKETS.items()]
        body += [[f"Similarity, {label} voices", num(old[k]), num(new[k]), f"{new[k] - old[k]:+.2f}"]
                 for k, label in [("sim_seen", "trained"), ("sim_unseen", "new")]]
        body.append(["Speed vs real time, 4 CPU cores", speed(old.get("rtf")), speed(new.get("rtf")), ""])
        parts += [f"\n**What the larger model changed** ({by_id[PREVIOUS]['size']} to {by_id[OURS]['size']} "
                  "parameters, same data).\n",
                  rows(["", by_id[PREVIOUS]["name"], by_id[OURS]["name"], "Change"], body)]
    return "\n".join(parts)


def replace(text: str, tag: str, content: str) -> tuple[str, int]:
    block = f"<!-- {tag}:start -->\n{content}\n<!-- {tag}:end -->"
    return re.subn(rf"<!-- {tag}:start -->.*?<!-- {tag}:end -->", lambda _: block, text, flags=re.S)


def main() -> None:
    data = json.loads((ROOT / "web/bench/results.json").read_text(encoding="utf-8"))
    systems, clips = data["systems"], data["clips"]
    summary, detail = summary_table(systems), details(systems, clips)
    for file in FILES:
        path = ROOT / file
        text = path.read_text(encoding="utf-8")
        text, a = replace(text, "results", summary)
        text, b = replace(text, "details", detail)
        if a or b:
            path.write_text(text, encoding="utf-8")
            print(f"updated {file}")
    print(summary)


if __name__ == "__main__":
    main()
