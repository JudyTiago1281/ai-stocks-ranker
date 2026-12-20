"""ai-stocks mini demo: explainable factor scoring for AI names."""
import argparse
import csv
import io

SNAPSHOT = """ticker,name,rev_growth,mom_6m,pe
NVDA,NVIDIA,0.62,0.48,55.0
AMD,AMD,0.18,0.12,42.0
AVGO,Broadcom,0.44,0.33,38.0
MSFT,Microsoft,0.16,0.09,34.0
META,Meta,0.22,0.27,26.0"""

WEIGHTS = {"growth": 0.40, "momentum": 0.35, "valuation": 0.25}


def _norm(values, invert=False):
    lo, hi = min(values), max(values)
    if hi == lo:
        return [0.5] * len(values)
    out = [(v - lo) / (hi - lo) for v in values]
    return [1 - x for x in out] if invert else out


def score(rows):
    growth = _norm([float(r["rev_growth"]) for r in rows])
    momentum = _norm([float(r["mom_6m"]) for r in rows])
    valuation = _norm([float(r["pe"]) for r in rows], invert=True)
    scored = []
    for r, g, m, v in zip(rows, growth, momentum, valuation):
        total = WEIGHTS["growth"] * g + WEIGHTS["momentum"] * m + WEIGHTS["valuation"] * v
        scored.append({
            "ticker": r["ticker"],
            "score": round(total * 100, 1),
            "growth": round(g * 100, 1),
            "momentum": round(m * 100, 1),
            "valuation": round(v * 100, 1),
        })
    return sorted(scored, key=lambda x: x["score"], reverse=True)


def main():
    ap = argparse.ArgumentParser(description="ai-stocks mini ranker")
    ap.add_argument("-n", "--top", type=int, default=5)
    args = ap.parse_args()
    rows = list(csv.DictReader(io.StringIO(SNAPSHOT)))
    print(f"{'TICKER':<8}{'SCORE':>8}{'GROWTH':>8}{'MOMENTUM':>10}{'VALUATION':>11}")
    for s in score(rows)[:args.top]:
        print(f"{s['ticker']:<8}{s['score']:>8}{s['growth']:>8}{s['momentum']:>10}{s['valuation']:>11}")


if __name__ == "__main__":
    main()
