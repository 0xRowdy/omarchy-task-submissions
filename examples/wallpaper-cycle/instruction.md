Pressing “next background” twice quickly in Omarchy sometimes shows the same
wallpaper twice. Fix `next_background(paths, selected, linked)` in
`/app/helper.py`.

- `paths` is a sorted list of distinct filenames. Return the next filename in
  order, wrapping at the end. Leave the input list unchanged.
- The shell's pending `selected` path takes precedence over the on-disk
  `linked` path. Use the link only when the selection is empty or None.
- If the resulting path is unknown, start at the first file. Return None
  when there are no files.
