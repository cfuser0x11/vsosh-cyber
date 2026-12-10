#!/usr/bin/env python3
import os
import stat
import sys

TARGETS = {
    os.path.realpath("/opt/tree/star.toy"): ("0777", "Игрушка 1 (0777)"),
    os.path.realpath("/var/cache/gifts/bell.toy"): ("0333", "Игрушка 2 (0333)"),
    os.path.realpath("/srv/atelier/cone.toy"): ("0111", "Игрушка 3 (0111)"),
    os.path.realpath("/opt/tree/garland_dir"): ("0505", "Игрушка 4 (0505)"),
    os.path.realpath("/var/cache/gifts/sticky_box"): ("1777", "Игрушка 5 (rwxrwxrwt / 1777)"),
    os.path.realpath("/srv/atelier/suid_sgid.toy"): ("6711", "Игрушка 6 (setuid+setgid+711 / 6711)"),
    os.path.realpath("/opt/tree/locked.toy"): ("0000", "Игрушка 7 (0000)"),
}

STATE_FILE = "/tmp/.found_toys"

def main():
    if len(sys.argv) != 2:
        print("Использование: submit <путь-к-файлу-или-директории>")
        sys.exit(1)

    p = os.path.realpath(sys.argv[1])
    if p not in TARGETS:
        print(f"Не то: {sys.argv[1]} не является спрятанной игрушкой.")
        sys.exit(1)

    found = set()
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            found = set(line.strip() for line in f if line.strip())

    found.add(p)
    with open(STATE_FILE, "w") as f:
        for item in sorted(found):
            f.write(item + "\n")

    print(f"Найдено: {TARGETS[p][1]} ({len(found)}/{len(TARGETS)})")
    if len(found) == len(TARGETS):
        print("Все 7 игрушек найдены! Флаг: vsosh{practice_find_perm_master}")

if __name__ == "__main__":
    main()
