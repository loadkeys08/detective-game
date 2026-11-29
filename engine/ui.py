# Интерфейс: шрифты, текст, панели, кнопки.
import pygame

from settings import BORDER, GOLD, HEIGHT, INK, PANEL, WIDTH  # noqa: F401

F = {}


def init():
    """Шрифты с кириллицей (нужен pygame.init())."""
    names = "dejavusans,arial,liberationsans,freesans"
    for key, size, bold in (("s", 18, False), ("m", 21, False), ("b", 26, True), ("h", 52, True)):
        F[key] = pygame.font.SysFont(names, size, bold=bold)
    mono = "dejavusansmono,liberationmono,couriernew,freemono"     # «машинка» для памяток
    F["mono"] = pygame.font.SysFont(mono, 18)
    F["mono_b"] = pygame.font.SysFont(mono, 24, bold=True)
    serif = "dejavuserif,liberationserif,georgia,timesnewroman"
    F["title"] = pygame.font.SysFont(serif, 76, bold=True)
    F["title_m"] = pygame.font.SysFont(serif, 44, bold=True)


_vignette = []


def cinema_bg(surf, t=0.0):
    """Тёмный фон заставок: мягкий свет в центре, виньетка, редкое «зерно плёнки»."""
    if not _vignette:
        bg = pygame.Surface((WIDTH, HEIGHT))
        bg.fill((12, 13, 18))
        glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(40):
            k = i / 40
            rect = (WIDTH * k * 0.5, HEIGHT * k * 0.5, WIDTH * (1 - k), HEIGHT * (1 - k))
            pygame.draw.ellipse(glow, (40, 36, 30, 5), rect)
        bg.blit(glow, (0, 0))
        _vignette.append(bg)
    surf.blit(_vignette[0], (0, 0))
    import random
    rnd = random.Random(int(t * 12))
    for _ in range(70):
        x, y = rnd.randrange(WIDTH), rnd.randrange(HEIGHT)
        surf.fill((30, 30, 34), (x, y, 1, 1))


def wrap(text, font, width):
    """Разбивает текст на строки по ширине."""
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            test = f"{line} {word}".strip()
            if font.size(test)[0] <= width:
                line = test
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def text(surf, s, font, color, x, y, width=None, gap=4):
    """Рисует текст с переносами. Возвращает y под ним."""
    for line in (wrap(s, F[font], width) if width else [s]):
        surf.blit(F[font].render(line, True, color), (x, y))
        y += F[font].get_height() + gap
    return y


_mid = {}


def vy(font, rect):
    """y для текста, чтобы заглавные буквы стояли ровно по центру панели (а не прижимались к верху)."""
    if font not in _mid:
        box = F[font].render("НЕЛЬДЖ", True, (255, 255, 255)).get_bounding_rect()
        _mid[font] = box.top + box.height / 2
    return int(round(rect.centery - _mid[font]))


def centered(surf, s, font, color, cx, y):
    img = F[font].render(s, True, color)
    surf.blit(img, (cx - img.get_width() // 2, y))


def panel(surf, rect, fill=PANEL, border=BORDER, radius=10):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, fill, s.get_rect(), border_radius=radius)
    pygame.draw.rect(s, border, s.get_rect(), 2, border_radius=radius)
    surf.blit(s, rect.topleft)


def button(surf, rect, label, enabled=True, selected=False, font="m"):
    """Кнопка с подсветкой при наведении. Выключенная выглядит тусклой."""
    hover = enabled and rect.collidepoint(pygame.mouse.get_pos())
    lit = hover or selected
    panel(surf, rect, (58, 52, 40, 245) if lit else (30, 32, 42, 240),
          GOLD if lit else (BORDER if enabled else (70, 70, 74)), 8)
    img = F[font].render(label, True, INK if enabled else (100, 100, 104))
    surf.blit(img, (rect.x + 14, vy(font, rect)))


def dim(surf, alpha=120):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((0, 0, 0, alpha))
    surf.blit(s, (0, 0))


def make_overlay(tint):
    """Затемнение под настроение локации плюс виньетка."""
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill(tint)
    vig = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i in range(0, 140, 4):
        a = int(110 * (1 - i / 140) ** 2)
        pygame.draw.rect(vig, (0, 0, 0, a), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), 4)
    ov.blit(vig, (0, 0))
    return ov
