# Проверка клавиш: работает на любой раскладке (по физической клавише).
import pygame


def is_key(event, kscan, key):
    return event.scancode == kscan or event.key == key


def confirm(event):
    return is_key(event, pygame.KSCAN_E, pygame.K_e) or event.key in (pygame.K_RETURN, pygame.K_SPACE)


def escape(event):
    return is_key(event, pygame.KSCAN_ESCAPE, pygame.K_ESCAPE)


def tab(event):
    return is_key(event, pygame.KSCAN_TAB, pygame.K_TAB)
