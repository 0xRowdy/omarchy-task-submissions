def next_background(paths, selected, linked):
    if not paths:
        return None
    if linked not in paths:
        return paths[0]
    return paths[(paths.index(linked) + 1) % len(paths)]
