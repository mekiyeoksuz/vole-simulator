"""Otomatik test çalıştırıcı.

Her test iki dosyadan oluşur:
  tests/ADI.txt       makine dili programı
  tests/ADI.expected  çıktıda sırayla görünmesi gereken satırlar
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def run_test(name):
    program = os.path.join(HERE, name + ".txt")
    expected_path = os.path.join(HERE, name + ".expected")
    with open(expected_path, encoding="utf-8") as f:
        expected = [line.strip() for line in f if line.strip()]

    result = subprocess.run(
        [sys.executable, os.path.join(ROOT, "vole.py"), program],
        capture_output=True, text=True, timeout=10,
    )
    lines = [line.strip() for line in result.stdout.splitlines()]

    # beklenen satırlar çıktıda sırayla geçmeli
    pos = 0
    for want in expected:
        while pos < len(lines) and lines[pos] != want:
            pos += 1
        if pos == len(lines):
            return False, "bulunamadı: " + want
        pos += 1
    return True, ""


def main():
    names = sorted(f[:-4] for f in os.listdir(HERE) if f.endswith(".txt"))
    failed = 0
    for name in names:
        if not os.path.exists(os.path.join(HERE, name + ".expected")):
            print("ATLANDI", name, "(.expected yok)")
            continue
        try:
            ok, msg = run_test(name)
        except Exception as e:
            ok, msg = False, str(e)
        print(("GEÇTİ " if ok else "KALDI ") + name + ("" if ok else "  -> " + msg))
        failed += 0 if ok else 1
    print("\n%d test, %d kaldı" % (len(names), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())