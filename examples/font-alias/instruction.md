An Omarchy font picker shows every alias for the current monospace font.
Fix `current_font(output)` in `/app/helper.py`. The string contains the output
of `fc-match monospace -f '%{family}\n'`.

Return the first family on the first line. Families are comma-separated.
Trim surrounding whitespace, keep spaces inside names, and return an empty
string if the first family is missing.
