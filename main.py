# -*- coding: utf-8 -*-
"""
Крылосов.Каталог: Витрина Уфа
=============================
Информационное приложение-витрина (каталог товаров) для публикации в RuStore.

ВАЖНО (концепция проекта):
- Каталог полностью находится внутри APK и обновляется только
  с новой версией приложения (добавляет товары только разработчик).
- Приложение НЕ содержит онлайн-оплаты, корзины и встроенных покупок.
- Все сделки происходят ТОЛЬКО при личной встрече в г. Уфа.
- Кнопка «Связаться» открывает внешнюю ссылку CONTACT_LINK (ВКонтакте) —
  на Android через системный Intent (jnius), на ПК через модуль webbrowser.
- Приложение НЕ собирает и НЕ хранит персональные данные пользователей.

Разработчик: Дмитрий Крылосов (физическое лицо, г. Уфа, РФ)
"""

import os
import webbrowser

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image as KivyImage
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp, sp
from kivy.utils import platform

# Загружаем переменные окружения из файла .env (если он существует).
# На Android python-dotenv не критичен: там значения можно задать
# через buildozer.spec (ENV) — поэтому импорт делаем устойчивым.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # На устройстве .env может отсутствовать — используем дефолты.

# ---------------------------------------------------------------------------
# НАСТРОЙКИ ПРИЛОЖЕНИЯ (переменные среды + значения по умолчанию)
# ---------------------------------------------------------------------------
APP_TITLE = "Крылосов.Каталог: Витрина Уфа"

# Ссылка для связи: страница ВКонтакте разработчика (основной контакт).
CONTACT_LINK = os.getenv("CONTACT_LINK", "https://vk.ru/python_dikrylosov")  # обязательная
DEVELOPER_NAME = os.getenv("DEVELOPER_NAME", "Дмитрий Крылосов")        # необязательная
CITY = os.getenv("CITY", "Уфа")                                         # необязательная
DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() in ("1", "true", "yes", "on")  # необязательная

# ---------------------------------------------------------------------------
# ДАННЫЕ КАТАЛОГА
# Каталог полностью находится внутри APK: добавление/изменение товаров
# возможно ТОЛЬКО через исходный код с последующим выпуском новой версии.
# Структура позиции: id, category, title, price, description, date_added, image (опц.).
#
# ВАЖНО: каталог наполняет ТОЛЬКО разработчик (Дмитрий Крылосов).
# Пользователи ничего не добавляют и не редактируют — приложение
# является чисто информационной витриной.
#
# date_added — дата добавления товара в каталог (обновляется при
# редактировании описания/цены; формат ГГГГ-ММ-ДД, отображается как ДД.ММ.ГГГГ).
# Разделы (category): например «Юридическое», «Детали» и т.д.
# ---------------------------------------------------------------------------
PRODUCTS = [
    {
        # Первый товар-услуга: юридическая помощь
        "id": "legal-001",
        "category": "Юридическое",
        "title": "Анализ правонарушения и составление заявления в суд",
        # Ориентировочная цена: финальная стоимость согласовывается
        # после разбора ситуации (см. описание).
        "price": "от 3 000 ₽",
        "date_added": "2026-12-11",
        "description": "Услуга: правовой анализ ситуации (правонарушения), "
                       "подготовка и составление заявления/иска в суд. "
                       "Работаю лично, г. Уфа. Стоимость и сроки "
                       "согласовываются после разбора ситуации.",
        "image": "",  # путь к картинке или URL (пока не используется в UI)
    },
    {
        # Второй товар: крепёж (детали)
        "id": "detail-001",
        "category": "Детали",
        "title": "Болт М6",
        # Цена за штуку (ориентировочная, уточняется при встрече).
        "price": "15 ₽/шт",
        "date_added": "2026-12-11",
        "description": "Крепёжная деталь. Характеристики: резьба М6, "
                       "шаг резьбы 1.5 мм, класс прочности 5.8. "
                       "Осмотр и передача при личной встрече, г. Уфа.",
        "image": "assets/bolt_m6.png",
        "in_stock": True,
        "quantity": 120,
    },
    {
        # Третий товар: крепёж (детали)
        "id": "detail-002",
        "category": "Детали",
        "title": "Гайка М6",
        # Цена за штуку (ориентировочная, уточняется при встрече).
        "price": "8 ₽/шт",
        "date_added": "2026-12-11",
        "description": "Крепёжная деталь. Характеристики: резьба М6, "
                       "шаг резьбы 1.5 мм. Осмотр и передача при личной "
                       "встрече, г. Уфа.",
        "image": "assets/nut_m6.png",
        "in_stock": True,
        "quantity": 200,
    },
    {
        # Четвёртый товар: крепёж (детали)
        "id": "detail-003",
        "category": "Детали",
        "title": "Шайба М6",
        # Цена за штуку (ориентировочная, уточняется при встрече).
        "price": "3 ₽/шт",
        "date_added": "2026-12-19",
        "description": "Крепёжная деталь. Характеристики: плоская шайба под "
                       "резьбу М6, внутренний диаметр 6,4 мм, наружный 12 мм, "
                       "толщина 1,6 мм. Осмотр и передача при личной встрече, "
                       "г. Уфа.",
        "image": "assets/washer_m6.png",
        "in_stock": True,
        "quantity": 300,
    },
    {
        # Пятый товар: крепёж (детали)
        "id": "detail-004",
        "category": "Детали",
        "title": "Шайба гроверная М6",
        # Цена за штуку (ориентировочная, уточняется при встрече).
        "price": "4 ₽/шт",
        "date_added": "2026-12-19",
        "description": "Крепёжная деталь. Характеристики: гроверная "
                       "(пружинная) шайба под резьбу М6, внутренний диаметр "
                       "6,1 мм, наружный 11 мм, толщина 1,6 мм. Осмотр и "
                       "передача при личной встрече, г. Уфа.",
        "image": "assets/lock_washer_m6.png",
        "in_stock": True,
        "quantity": 250,
    },
]

# Цвета разделов (если раздела нет в словаре — используется COLOR_CATEGORY)
CATEGORY_COLORS = {
    "Юридическое": (0.45, 0.24, 0.55, 1),  # фиолетовый — юридические услуги
    "Детали": (0.55, 0.42, 0.20, 1),       # бронзово-коричневый — детали/крепёж
}

# Разделы каталога формируем автоматически из PRODUCTS (по порядку появления),
# чтобы при добавлении нового товара не забыть обновить список вручную.
CATEGORIES = []
for _p in PRODUCTS:
    _cat = (_p.get("category") or "").strip()
    if _cat and _cat not in CATEGORIES:
        CATEGORIES.append(_cat)


def format_date_ru(iso_date: str) -> str:
    """ГГГГ-ММ-ДД -> ДД.ММ.ГГГГ (для отображения даты добавления товара)."""
    try:
        y, m, d = iso_date.strip().split("-")
        return f"{d}.{m}.{y}"
    except Exception:
        return iso_date  # если формат unexpected — показываем как есть


# ---------------------------------------------------------------------------
# ЦВЕТОВАЯ СХЕМА (простой читаемый стиль «витрины»)
# ---------------------------------------------------------------------------
COLOR_BG = (0.96, 0.96, 0.94, 1)          # фон окна
COLOR_HEADER = (0.13, 0.27, 0.42, 1)      # тёмно-синяя шапка
COLOR_DISCLAIMER = (0.98, 0.93, 0.80, 1)  # кремовый блок-дисклеймер
COLOR_CARD = (1, 1, 1, 1)                 # белая карточка
COLOR_CARD_BORDER = (0.82, 0.82, 0.80, 1)
COLOR_TEXT = (0.12, 0.12, 0.12, 1)        # основной текст
COLOR_PRICE = (0.05, 0.45, 0.20, 1)       # зелёная цена
COLOR_BUTTON = (0.13, 0.47, 0.71, 1)      # кнопка «Связаться»
COLOR_CATEGORY = (0.13, 0.27, 0.42, 1)    # цвет бейджа раздела (по умолчанию)
COLOR_STOCK_OK_BG = (0.86, 0.97, 0.89, 1)   # бейдж «в наличии»
COLOR_STOCK_OK_TEXT = (0.06, 0.45, 0.22, 1)
COLOR_STOCK_OUT_BG = (0.99, 0.89, 0.89, 1)  # бейдж «нет в наличии»
COLOR_STOCK_OUT_TEXT = (0.72, 0.11, 0.11, 1)


def open_contact_link(url: str) -> None:
    """
    Открывает ссылку для связи кроссплатформенно:
    - Android: системный Intent (открывается приложение ВКонтакте или браузер),
      вызывается через pyjnius, входящий в состав python-for-android.
    - Desktop (Windows/Linux/macOS): стандартный модуль webbrowser.
    """
    if platform == "android":
        try:
            # jnius доступен только на Android-сборке
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")

            activity = PythonActivity.mActivity
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            activity.startActivity(intent)
        except Exception as exc:  # noqa: BLE001 — показываем ошибку только в отладке
            if DEBUG_MODE:
                print(f"[DEBUG] Не удалось открыть Intent на Android: {exc}")
            # Запасной вариант на случай проблем с jnius
            try:
                webbrowser.open(url)
            except Exception:
                pass
    else:
        # ПК: открываем ссылку в браузере по умолчанию
        webbrowser.open(url)


def make_wrapped_label(text: str, *, font_size: str, color, bold: bool = False,
                       markup: bool = False, halign: str = "left") -> Label:
    """Label, который переносит текст по ширине родителя и сам считает высоту."""
    lbl = Label(
        text=text,
        font_size=font_size,
        color=color,
        bold=bold,
        markup=markup,
        halign=halign,
        valign="top",
        size_hint_y=None,
    )
    # text_size задаём по фактической ширине — без этого Kivy рисует одну длинную строку
    lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
    lbl.bind(texture_size=lambda inst, sz: setattr(inst, "height", sz[1]))
    return lbl


class TextBadge(BoxLayout):
    """Компактный цветной бейдж: ширина и высота подстраиваются под текст."""

    def __init__(self, text: str, bg_color, text_color=(1, 1, 1, 1),
                 font_size: int = 12, height=None, **kwargs):
        height = height or dp(24)
        super().__init__(size_hint=(None, None), height=height,
                         padding=[dp(10), 0], **kwargs)
        core = CoreLabel(text=text, font_size=sp(font_size), bold=True)
        core.refresh()
        self.width = core.texture.size[0] + dp(20)
        lbl = Label(
            text=text, font_size=f"{font_size}sp", bold=True, color=text_color,
            halign="center", valign="middle",
        )
        lbl.bind(size=lambda inst, size: setattr(inst, "text_size", size))
        self.add_widget(lbl)
        from kivy.graphics import Color, RoundedRectangle
        with self.canvas.before:
            self._bg_color = Color(*bg_color)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[height / 2])
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_args):
        self._bg.pos, self._bg.size = self.pos, self.size


def format_stock(product: dict):
    """(текст, фон, цвет текста) для бейджа наличия; None — если данных нет."""
    if "in_stock" not in product and "quantity" not in product:
        return None
    qty = product.get("quantity")
    in_stock = bool(product.get("in_stock", qty is None or qty > 0))
    if not in_stock:
        return "Нет в наличии", COLOR_STOCK_OUT_BG, COLOR_STOCK_OUT_TEXT
    if qty is None:
        return "В наличии", COLOR_STOCK_OK_BG, COLOR_STOCK_OK_TEXT
    return f"В наличии · {qty} шт", COLOR_STOCK_OK_BG, COLOR_STOCK_OK_TEXT


class RoundedButton(Button):
    """Кнопка с плоской заливкой и скруглёнными углами (реакция на нажатие)."""

    def __init__(self, bg_color, text_color=(1, 1, 1, 1), radius=dp(10), **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        super().__init__(
            background_color=(0, 0, 0, 0), color=text_color, **kwargs
        )
        self._bg_color = tuple(bg_color)
        from kivy.graphics import Color, RoundedRectangle
        with self.canvas.before:
            self._color = Color(*self._bg_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[radius])
        self.bind(pos=self._sync, size=self._sync, state=self._sync)

    def set_colors(self, bg_color, text_color):
        self._bg_color = tuple(bg_color)
        self.color = text_color
        self._sync()

    def _sync(self, *_args):
        self._rect.pos, self._rect.size = self.pos, self.size
        r, g, b, a = self._bg_color
        if self.state == "down":
            r, g, b = r * 0.84, g * 0.84, b * 0.84
        self._color.rgba = (r, g, b, a)


class ProductCard(BoxLayout):
    """Карточка позиции: раздел, название, цена, описание, кнопка «Связаться»."""

    def __init__(self, product: dict, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None, **kwargs)

        self.product_id = product["id"]
        self.contact_url = CONTACT_LINK

        # Высота карточки подстраивается под содержимое (для ScrollView)
        self.bind(minimum_height=self.setter("height"))

        self.padding = [dp(14), dp(14), dp(14), dp(14)]
        self.spacing = dp(8)
        # --- фон и рамка карточки ---
        with self.canvas.before:
            from kivy.graphics import Color, Line, RoundedRectangle

            self._shadow_color = Color(0, 0, 0, 0.06)
            self._shadow = RoundedRectangle(
                pos=(self.x, self.y - dp(2)), size=self.size, radius=[dp(12)]
            )
            self._bg_color = Color(*COLOR_CARD)
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(12)]
            )
            self._border_color = Color(*COLOR_CARD_BORDER)
            self._border = Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(12)),
                width=dp(1.2),
            )
        self.bind(pos=self._update_graphics, size=self._update_graphics)

        # Фото товара (если задано в PRODUCTS["image"] и файл существует)
        image_path = (product.get("image") or "").strip()
        if image_path and "://" not in image_path and not os.path.isabs(image_path):
            image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), image_path)
        if image_path and os.path.exists(image_path):
            self.add_widget(KivyImage(
                source=image_path,
                size_hint_y=None,
                height=dp(176),
                fit_mode="contain",
            ))

        # Бейдж раздела (например «Юридическое») — если у позиции задан category
        category = (product.get("category") or "").strip()
        if category:
            badge_color = CATEGORY_COLORS.get(category, COLOR_CATEGORY)
            self.add_widget(TextBadge(category, badge_color))

        # Название позиции/товара
        self.add_widget(make_wrapped_label(
            product["title"], font_size="18sp", color=COLOR_TEXT, bold=True
        ))

        # Цена
        self.add_widget(make_wrapped_label(
            product["price"], font_size="20sp", color=COLOR_PRICE, bold=True
        ))

        # Наличие и количество (если заданы в PRODUCTS)
        stock = format_stock(product)
        if stock is not None:
            self.add_widget(TextBadge(
                stock[0], stock[1], text_color=stock[2],
                font_size=11, height=dp(22),
            ))

        # Описание
        self.add_widget(make_wrapped_label(
            product["description"], font_size="14sp", color=COLOR_TEXT
        ))

        # Дата добавления товара в каталог (мелкая серая строка)
        date_added = (product.get("date_added") or "").strip()
        if date_added:
            self.add_widget(make_wrapped_label(
                f"[color=888888]Добавлено:[/color] {format_date_ru(date_added)}",
                font_size="11sp", color=(0.55, 0.55, 0.55, 1), markup=True,
            ))

        # Кнопка «Связаться» — открывает CONTACT_LINK (ВКонтакте)
        btn = RoundedButton(
            COLOR_BUTTON,
            text="Связаться · ВКонтакте",
            size_hint_y=None,
            height=dp(46),
            radius=dp(10),
            bold=True,
            font_size="16sp",
        )
        btn.bind(on_press=self.on_contact_pressed)
        self.add_widget(btn)

    def _update_graphics(self, *_args):
        """Синхронизирует графические примитивы фона/рамки с размером карточки."""
        self._bg_rect.pos, self._bg_rect.size = self.pos, self.size
        self._shadow.pos = (self.x, self.y - dp(2))
        self._shadow.size = self.size
        self._border.rounded_rectangle = (
            self.x, self.y, self.width, self.height, dp(12)
        )

    def on_contact_pressed(self, *_args):
        """Обработчик кнопки «Связаться»: открытие ссылки для личной встречи."""
        url = self.contact_url
        if DEBUG_MODE:
            print(f"[DEBUG] Товар {self.product_id}: открываем контакт {url}")
        open_contact_link(url)


class CatalogApp(App):
    """Главное приложение-витрина."""

    def build(self):
        self.title = APP_TITLE

        # Подгоняем окно под мобильный формат на ПК для наглядности
        if platform != "android":
            Window.size = (420, 760)
            Window.clearcolor = COLOR_BG

        root = BoxLayout(orientation="vertical", padding=0, spacing=0)

        # ---------------- Шапка ----------------
        header = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(12), dp(8)])
        with header.canvas.before:
            from kivy.graphics import Color, Rectangle
            header_bg_color = Color(*COLOR_HEADER)
            header_rect = Rectangle(pos=header.pos, size=header.size)
            header.bind(
                pos=lambda *_: setattr(header_rect, "pos", header.pos),
                size=lambda *_: setattr(header_rect, "size", header.size),
            )
        header_title = Label(
            text=APP_TITLE,
            font_size="19sp",
            bold=True,
            color=(1, 1, 1, 1),
            halign="center",
            valign="middle",
            size_hint_y=None,
        )
        header_title.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        header_title.bind(texture_size=lambda inst, sz: setattr(inst, "height", sz[1]))
        header_sub = Label(
            text=f"Город: {CITY} · Разработчик: {DEVELOPER_NAME}",
            font_size="12sp",
            color=(1, 1, 1, 1),
            halign="center",
            valign="middle",
            size_hint_y=None,
        )
        header_sub.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        header_sub.bind(texture_size=lambda inst, sz: setattr(inst, "height", sz[1]))
        header.add_widget(header_title)
        header.add_widget(header_sub)
        header.bind(minimum_height=header.setter("height"))
        root.add_widget(header)

        # ---------------- Дисклеймер ----------------
        disclaimer_box = BoxLayout(size_hint_y=None, padding=[dp(12), dp(8)])
        disclaimer = Label(
            text=(
                "[b]Внимание:[/b] это информационная витрина.\n"
                "Онлайн-оплата, корзина и покупка в приложении отсутствуют.\n"
                f"Все сделки — только при личной встрече в г. {CITY}."
            ),
            markup=True,
            font_size="13sp",
            color=(0.35, 0.28, 0.10, 1),
            halign="center",
            valign="middle",
            size_hint_y=None,
        )
        disclaimer.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        disclaimer.bind(texture_size=lambda inst, sz: setattr(inst, "height", sz[1]))
        disclaimer_box.add_widget(disclaimer)
        disclaimer_box.bind(minimum_height=disclaimer_box.setter("height"))
        with disclaimer_box.canvas.before:
            disc_bg_color = Color(*COLOR_DISCLAIMER)
            disc_rect = Rectangle(pos=disclaimer_box.pos, size=disclaimer_box.size)
            disclaimer_box.bind(
                pos=lambda *_: setattr(disc_rect, "pos", disclaimer_box.pos),
                size=lambda *_: setattr(disc_rect, "size", disclaimer_box.size),
            )
        root.add_widget(disclaimer_box)

        # ---------------- Фильтр по разделам ----------------
        # Кнопки: «Все» + один раздел на каждый уникальный category из PRODUCTS.
        # Активная кнопка подсвечивается (background_normal — цвет раздела).
        filter_scroll = ScrollView(
            size_hint_y=None, height=dp(44), do_scroll_y=False, bar_width=0
        )
        filter_row = BoxLayout(
            size_hint=(None, None), height=dp(44), spacing=dp(6),
            padding=[dp(10), dp(4)],
        )
        filter_row.bind(minimum_width=filter_row.setter("width"))
        self._filter_buttons = []          # список кнопок для перекраски
        self._active_filter = "Все"        # текущий выбранный раздел
        self._cards_by_product = {}        # id товара -> карточка (для фильтрации)

        def make_filter_btn(name: str):
            btn = RoundedButton(
                (0.88, 0.88, 0.86, 1),
                text=name,
                size_hint_x=None,
                width=dp(104),
                font_size="13sp",
                bold=True,
                radius=dp(8),
            )
            btn.filter_name = name
            btn.bind(on_press=self.on_filter_pressed)
            self._filter_buttons.append(btn)
            filter_row.add_widget(btn)

        make_filter_btn("Все")
        for cat in CATEGORIES:
            make_filter_btn(cat)
        self._style_filter_buttons()
        filter_scroll.add_widget(filter_row)
        root.add_widget(filter_scroll)

        # ---------------- Прокручиваемый список карточек ----------------
        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        # GridLayout с фиксированной шириной колонки и авторазмером высоты
        grid = GridLayout(
            cols=1,
            spacing=dp(10),
            padding=[dp(10), dp(10), dp(10), dp(12)],
            size_hint_y=None,
        )
        grid.bind(minimum_height=grid.setter("height"))

        for product in PRODUCTS:
            card = ProductCard(product)
            self._cards_by_product[product["id"]] = card
            grid.add_widget(card)

        scroll.add_widget(grid)
        root.add_widget(scroll)
        self._scroll = scroll
        self._grid = grid

        # ---------------- Подвал ----------------
        footer = Label(
            text=(
                f"© {DEVELOPER_NAME} · {CITY}\n"
                "Приложение не собирает персональные данные"
            ),
            font_size="11sp",
            color=(0.45, 0.45, 0.45, 1),
            halign="center",
            size_hint_y=None,
            height=dp(46),
        )
        root.add_widget(footer)

        return root

    # ---------------- Логика фильтра по разделам ----------------
    def on_filter_pressed(self, btn):
        """Клик по кнопке раздела: показываем только товары выбранного раздела."""
        self._active_filter = getattr(btn, "filter_name", "Все")
        if DEBUG_MODE:
            print(f"[DEBUG] Фильтр раздела: {self._active_filter}")
        # Скрытые карточки убираем из GridLayout (а не opacity=0), чтобы не было пустот
        self._grid.clear_widgets()
        for product in PRODUCTS:
            card = self._cards_by_product.get(product["id"])
            if card is None:
                continue
            cat = (product.get("category") or "").strip()
            if self._active_filter == "Все" or cat == self._active_filter:
                self._grid.add_widget(card)
        self._scroll.scroll_y = 1.0
        Clock.schedule_once(lambda *_: setattr(self._scroll, "scroll_y", 1.0), 0)
        self._style_filter_buttons()

    def _style_filter_buttons(self):
        """Подсветка активной кнопки фильтра (цвет раздела или синий для «Все»)."""
        for b in self._filter_buttons:
            name = getattr(b, "filter_name", "Все")
            if name == self._active_filter:
                b.set_colors(CATEGORY_COLORS.get(name, COLOR_BUTTON), (1, 1, 1, 1))
            else:
                b.set_colors((0.88, 0.88, 0.86, 1), (0.25, 0.25, 0.25, 1))


if __name__ == "__main__":
    if DEBUG_MODE:
        print("[DEBUG] Режим отладки включён (DEBUG_MODE=true)")
        print(f"[DEBUG] CONTACT_LINK = {CONTACT_LINK}")
    CatalogApp().run()
