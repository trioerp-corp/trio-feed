"""Lists the player photographs that Trio has permission to show: site/football/photos/<player id>.jpg|png|webp.
credits.txt beside them (optional): one line per photograph, «51509 = the photographer or agency». Runs on every deploy."""
import json
import pathlib
import re

D = pathlib.Path(__file__).resolve().parents[1] / "site" / "football" / "photos"


def main():
    D.mkdir(parents=True, exist_ok=True)
    f, cred, out = D / "credits.txt", {}, {}
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"\s*(\d+)\s*=\s*(.{1,80})", line)
            if m:
                cred[m[1]] = m[2].strip()
    for p in sorted(D.iterdir()):
        if re.fullmatch(r"\d+\.(jpg|jpeg|png|webp)", p.name) and p.stat().st_size <= 600_000:
            out[p.stem] = {"file": p.name, **({"credit": cred[p.stem]} if p.stem in cred else {})}
        elif p.name not in ("photos.json", "credits.txt"):
            print("skipped:", p.name)
    (D / "photos.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(len(out), "photos")


if __name__ == "__main__":
    main()
