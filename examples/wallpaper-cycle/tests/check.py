import sys

sys.path.insert(0, "/app")
from helper import next_background


def check(paths, selected, linked, expected):
    original = paths.copy()
    assert next_background(paths, selected, linked) == expected, (paths, selected, linked)
    assert paths == original, "Changed the wallpaper list"


check([], None, None, None)
for size in range(1, 9):
    files = [f"/theme/sky {i}.png" for i in range(size)]
    check(files, "deleted.png", files[0], files[0])
    check(files, None, None, files[0])
    for current, following in zip(files, files[1:] + files[:1]):
        check(files, "", current, following)
        check(files, None, current, following)
        check(files, current, None, following)
        check(files, current, files[0], following)
