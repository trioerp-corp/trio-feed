"""Lists the player photographs that Trio has permission to show: site/football/photos/<player id>.jpg|png|webp.
credits.txt beside them (optional): one line per photograph, «51509 = the photographer, the licence | https://link to the photograph's own page» (the link is optional). Runs on every deploy."""
import json
import pathlib
import re

D = pathlib.Path(__file__).resolve().parents[1] / "site" / "football" / "photos"


def main():
    D.mkdir(parents=True, exist_ok=True)
    f, cred, out = D / "credits.txt", {}, {}
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"\s*(\d+)\s*=\s*([^|]{1,120})(?:\|\s*(https://\S+))?", line)
            if m:
                cred[m[1]] = {"credit": m[2].strip(), **({"link": m[3]} if m[3] else {})}
    for p in sorted(D.iterdir()):
        if re.fullmatch(r"\d+\.(jpg|jpeg|png|webp)", p.name) and p.stat().st_size <= 600_000:
            out[p.stem] = {"file": p.name, **cred.get(p.stem, {})}
        elif p.name not in ("photos.json", "credits.txt"):
            print("skipped:", p.name)
    (D / "photos.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(len(out), "photos")


if __name__ == "__main__":
    main()
