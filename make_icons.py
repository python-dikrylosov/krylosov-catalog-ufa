# -*- coding: utf-8 -*-
"""
Генератор финальной иконки приложения «Крылосов.Каталог: Витрина Уфа».

Стилистика: витрина с полками (товары на полках), монограмма «К»,
скруглённый квадрат — стандартная форма иконок Android.

Запуск (на ПК или в среде разработки, нужен Pillow):
    python make_icons.py

Результат (перезаписывает текущие заглушки):
    assets/icon.png        512x512  — основная иконка
    assets/icon-256.png    256x256  — доп. размер
    assets/presplash.png   1024x1024 — заставка при старте

Buildozer на основе android.icon/android.presplash сам сгенерирует
все плотности (mdpi…xxxhdpi) при сборке APK.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Цветовая палитра приложения (совпадает с UI в main.py)
BG_TOP = (38, 50, 79)      # тёмно-синий градиент (верх)
BG_BOTTOM = (24, 32, 52)   # тёмно-синий градиент (низ)
SHELF = (232, 226, 210)    # кремовые полки
ACCENT = (46, 160, 67)     # зелёный акцент (цена/бирка)
WHITE = (245, 247, 250)    # белый (монограмма)
GOLD = (212, 175, 55)      # золотой (тонкая рамка)


def find_font(size: int):
    """Пытаемся найти системный жирный шрифт; если нет — дефолтный."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def rounded_mask(size: int, radius_ratio: float = 0.18) -> Image.Image:
    """Маска скруглённого квадрата (форма иконки Android)."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size - 1, size - 1],
                        radius=int(size * radius_ratio), fill=255)
    return mask


def draw_icon(size: int, with_frame: bool = True) -> Image.Image:
    """Рисует иконку: градиент + три полки витрины с товарами + монограмма К."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(layer)

    s = size / 512.0  # масштаб от базового макета 512x512

    # Вертикальный градиент фона
    for y in range(size):
        t = y / max(size - 1, 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        d.line([(0, y), (size, y)], fill=(r, g, b))

    # --- Полки витрины (три горизонтальные линии с «товарами») ---
    shelf_y_positions = [300, 380, 460]
    for i, sy in enumerate(shelf_y_positions):
        y = int(sy * s)
        x0, x1 = int(88 * s), int(424 * s)
        # сама полка
        d.rounded_rectangle([x0, y, x1, y + int(14 * s)],
                            radius=int(6 * s), fill=SHELF)
        # силуэты товаров над полкой (чем ниже ряд — тем крупнее)
        n_items = 3
        step = (x1 - x0) // (n_items * 2 + 1)
        h = int((34 + i * 10) * s)
        w = int((26 + i * 6) * s)
        for k in range(n_items):
            cx = x0 + step * (2 * k + 1)
            bx0, by0 = cx, y - h
            bx1, by1 = cx + w, y - int(3 * s)
            color = SHELF if k != 1 or i != 2 else ACCENT  # один товар — зелёная «бирка»
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(5 * s), fill=color)

    # --- Монограмма «К» в круге-медальоне сверху ---
    cxc, cyc = int(256 * s), int(150 * s)
    rad = int(92 * s)
    d.ellipse([cxc - rad, cyc - rad, cxc + rad, cyc + rad],
              fill=(255, 255, 255, 255), outline=GOLD, width=max(int(6 * s), 1))
    font = find_font(int(120 * s) if size >= 256 else 60)
    try:
        bb = d.textbbox((0, 0), "К", font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((cxc - tw / 2 - bb[0], cyc - th / 2 - bb[1]), "К",
               font=font, fill=(30, 42, 70))
    except Exception:
        d.text((cxc - rad // 2, cyc - rad // 2), "К", fill=(30, 42, 70))

    # Тонкая золотая рамка по краю (только для больших размеров)
    if with_frame and size >= 256:
        d.rounded_rectangle([int(8 * s), int(8 * s), size - int(9 * s), size - int(9 * s)],
                            radius=int(88 * s), outline=GOLD, width=max(int(6 * s), 1))

    # Обрезаем всё скруглённой маской
    img.paste(layer, (0, 0), rounded_mask(size))
    return img


def main() -> None:
    os.makedirs("assets", exist_ok=True)

    icon = draw_icon(512)
    icon.save("assets/icon.png")
    icon.resize((256, 256), Image.LANCZOS).save("assets/icon-256.png")

    # Сплэш: иконка по центру большого холста
    splash = Image.new("RGBA", (1024, 1024), BG_BOTTOM + (255,))
    d = ImageDraw.Draw(splash)
    big = draw_icon(512)
    splash.alpha_composite(big, ((1024 - 512) // 2, (1024 - 512) // 2))
    splash.save("assets/presplash.png")

    print("OK: assets/icon.png (512), assets/icon-256.png (256), "
          "assets/presplash.png (1024) обновлены.")


if __name__ == "__main__":
    main()
