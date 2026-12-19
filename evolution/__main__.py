"""轻量台账班次入口：
python -m evolution --append <json-file>   追加一条记录
python -m evolution --verify               校验哈希链
python -m evolution --shift <json-file>    班次：追加后输出报告（供 workflow 调用）
"""
import json
import sys

from .ledger import EvolutionLedger


def main(argv: list) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 1
    ledger = EvolutionLedger("ledger/evolution.jsonl")
    action = argv[1]
    if action == "--verify":
        ok = ledger.verify()
        print("ledger_ok" if ok else "ledger_broken")
        return 0 if ok else 2
    if action in ("--append", "--shift"):
        if len(argv) < 3:
            print("missing json file", file=sys.stderr)
            return 1
        with open(argv[2], "r", encoding="utf-8") as f:
            record = json.load(f)
        entry = ledger.append(record)
        ok = ledger.verify()
        print(json.dumps({"seq": entry["seq"], "seed_id": entry["seed_id"], "ledger_ok": ok}, ensure_ascii=False))
        return 0 if ok else 2
    print("unknown action", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
