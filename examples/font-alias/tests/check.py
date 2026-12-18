import sys

sys.path.insert(0, "/app")
from helper import current_font

for output, expected in [
    ("JetBrainsMono Nerd Font,JetBrainsMono NF\n", "JetBrainsMono Nerd Font"),
    ("  IBM Plex Mono  \nFallback\n", "IBM Plex Mono"),
    ("Fira Code\n", "Fira Code"),
    ("", ""),
    ("\nFallback", ""),
    (",Alias", ""),
]:
    assert current_font(output) == expected, repr(output)
