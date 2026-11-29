# Общая подготовка тестов: без окна и звука, корень проекта в путях.
# Сохранение и настройки игрока на время тестов откладываются в сторону и потом возвращаются.
import atexit
import os
import shutil
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

PLAYER_FILES = ("savegame.json", "settings.json")
_backup = tempfile.mkdtemp()
for _name in PLAYER_FILES:
    if os.path.exists(_name):
        shutil.copy(_name, _backup)


def _restore():
    """Возвращаем файлы игрока такими, какими они были до тестов."""
    for name in PLAYER_FILES:
        if os.path.exists(name):
            os.remove(name)
        saved = os.path.join(_backup, name)
        if os.path.exists(saved):
            shutil.copy(saved, name)
    shutil.rmtree(_backup, ignore_errors=True)


atexit.register(_restore)
