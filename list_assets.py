# Печатает структуру папки assets: папки, число картинок и размеры первых файлов.
import os
import pygame

ROOT = "assets"
SHOW = 5    # сколько файлов показывать в каждой папке

for folder, dirs, files in os.walk(ROOT):
    dirs.sort()
    pics = sorted(f for f in files if f.lower().endswith(".png"))
    other = len(files) - len(pics)
    pad = "  " * folder.count(os.sep)
    print(f"{pad}{os.path.basename(folder)}/  ({len(pics)} png, {other} др.)")
    for name in pics[:SHOW]:
        try:
            w, h = pygame.image.load(os.path.join(folder, name)).get_size()
            print(f"{pad}  {name}  {w}x{h}")
        except Exception:
            print(f"{pad}  {name}")
    if len(pics) > SHOW:
        print(f"{pad}  ... ещё {len(pics) - SHOW}")
