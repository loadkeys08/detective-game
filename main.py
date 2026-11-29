# Запуск игры: python3 main.py
import os

from core.game import Game

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))     # сохранения и настройки лежат рядом с игрой
    Game().run()
