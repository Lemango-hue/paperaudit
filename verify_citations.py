"""Re-check the citations of finished dossiers against the source files, without the pipeline that wrote them.

    python verify_citations.py <out_dir> <collection_dir>

For every <out_dir>/<paper>/dossier.json: each quote is looked up again in the PDF page it cites, each data cell is
read again from its file, each sum / count is recomputed. Prints "N of M confirmed" per paper and in total, and
lists what could not be confirmed. Exit code 0 when every citation is confirmed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paperaudit.citecheck import check_dossier  # noqa: E402


def find_folder(collection: Path, pid: str) -> Path | None:
    for p in [collection / pid] + list(collection.glob(f"*/{pid}")):
        if p.is_dir():
            return p
    return None


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    out, collection = Path(argv[0]), Path(argv[1])
    tot = ok = 0
    for f in sorted(out.glob("*/dossier.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        folder = find_folder(collection, d["paper_id"])
        if folder is None:
            print(f"{d['paper_id']}: paper folder not found under {collection}")
            continue
        # what the run fetched for this paper, and what the authors' scripts printed, are kept beside its dossier
        extra = [x for x in ("fetched", "ran") if (f.parent / x).is_dir() and not (folder / x).exists()]
        if extra:
            import shutil
            import tempfile

            tmp = Path(tempfile.mkdtemp(prefix="verify_")) / folder.name
            shutil.copytree(folder, tmp)
            for x in extra:
                shutil.copytree(f.parent / x, tmp / x)
            folder = tmp
        r = check_dossier(d, folder)
        tot += r["checked"]
        ok += r["confirmed"]
        print(f"{d['paper_id']}: {r['confirmed']} of {r['checked']} citations confirmed")
        for u in r["unresolved"]:
            print(f"   not confirmed: {u['cite']}  ({u['what'][:100]})")
    print(f"TOTAL: {ok} of {tot} citations confirmed")
    return 0 if tot and ok == tot else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
