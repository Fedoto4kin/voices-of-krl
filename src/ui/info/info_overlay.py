import os

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QFrame,
    QLabel,
    QHBoxLayout,
    QLayout,
    QStackedLayout,
)
from PySide6.QtCore import Qt
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtGui import QPainter, QPixmap, QColor, QPen

from src.ui.info.touch_dot import TouchDot
from src.ui.scaling import (
    available_size,
    kiosk_scale,
    scaled,
    MIN_SCALE,
    CARD_REF_WIDTH,
    CARD_MAX_SCREEN_RATIO,
)


def make_mini_marker(active: bool = False, radius: int = 32) -> QLabel:
    size = radius + 12

    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)

    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing)

    active_color = QColor("#a44546")
    inactive_color = active_color.darker(130)
    color = active_color if active else inactive_color

    if active:
        for i in range(1, 5):
            alpha = 40 - i * 8
            painter.setPen(QPen(QColor(255, 255, 255, alpha), 2 * i))
            painter.drawEllipse(
                (size - radius) // 2 - i,
                (size - radius) // 2 - i,
                radius + 2 * i,
                radius + 2 * i,
            )

    painter.setBrush(color)
    painter.setPen(QPen(Qt.black, 1))
    painter.drawEllipse(
        (size - radius) // 2,
        (size - radius) // 2,
        radius,
        radius,
    )
    painter.end()

    label = QLabel()
    label.setPixmap(pix)
    label.setFixedSize(size, size)
    label.setStyleSheet("background: transparent;")
    return label


class InfoOverlay(QWidget):
    def __init__(self, parent, project_root):
        super().__init__(parent)
        self.project_root = project_root
        self._scale = 1.0
        self._logo_pixmap_original = None

        self.card = None
        self.card_layout = None
        self._root_layout = None
        self.touch_dot = None
        self.cta_label = None

        self._font_labels: list[tuple[QLabel, int, bool, int]] = []
        self._svg_icons: list[tuple[QSvgWidget, int]] = []
        self._layouts: list[tuple[QLayout, tuple[int, int, int, int] | None, int]] = []
        self._marker_labels: list[tuple[QLabel, bool, int]] = []
        self._action_cards: list[QFrame] = []
        self._logo_label: QLabel | None = None
        self._cta_block: QWidget | None = None
        self._logo_row_layout: QHBoxLayout | None = None

        self._build_ui()
        self.card.installEventFilter(self)

    def _asset(self, *parts: str) -> str:
        return os.path.join(self.project_root, "assets", *parts)

    def _track_layout(
        self,
        layout: QLayout,
        margins: tuple[int, int, int, int],
        spacing: int,
    ) -> None:
        self._layouts.append((layout, margins, spacing))

    def _track_font(
        self,
        label: QLabel,
        base_px: int,
        bold: bool = False,
        margin_bottom: int = 0,
    ) -> None:
        self._font_labels.append((label, base_px, bold, margin_bottom))

    def _track_svg(self, widget: QSvgWidget, base_size: int) -> None:
        self._svg_icons.append((widget, base_size))

    def _make_action_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("actionCard")
        self._action_cards.append(card)
        return card

    def _make_gesture_column(self, svg_name: str, caption: str) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        col = QVBoxLayout(w)
        col.setSpacing(6)
        self._track_layout(col, (0, 0, 0, 0), 6)

        icon = QSvgWidget(self._asset("info", svg_name))
        icon.setStyleSheet("background: transparent;")
        col.addWidget(icon, alignment=Qt.AlignCenter)
        self._track_svg(icon, 64)

        lbl = QLabel(caption)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("color: white; background: transparent;")
        col.addWidget(lbl)
        self._track_font(lbl, 16)

        return w

    def _add_marker_row(self, layout: QVBoxLayout, active: bool, title_text: str) -> None:
        row = QHBoxLayout()
        row.setSpacing(16)
        self._track_layout(row, None, 16)

        marker = make_mini_marker(active=active, radius=32)
        row.addWidget(marker, alignment=Qt.AlignCenter)
        self._marker_labels.append((marker, active, 32))

        title = QLabel(title_text)
        title.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        title.setWordWrap(True)
        title.setStyleSheet("color: white;")
        row.addWidget(title, stretch=1)
        self._track_font(title, 19, bold=True)

        layout.addLayout(row)

    def _build_ui(self) -> None:
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 128);")

        self._root_layout = QVBoxLayout(self)
        self._root_layout.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)
        self._track_layout(self._root_layout, (0, 40, 0, 40), 0)

        self._root_layout.addStretch(1)

        self.card = QFrame()
        self.card.setObjectName("infoCard")
        self._root_layout.addWidget(self.card, alignment=Qt.AlignHCenter)

        self._root_layout.addStretch(1)

        self.card_layout = QVBoxLayout(self.card)
        self._track_layout(self.card_layout, (30, 30, 30, 30), 10)

        title = QLabel("Голоса Тверской Карелии")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: white;")
        self.card_layout.addWidget(title)
        self._track_font(title, 26, bold=True, margin_bottom=18)

        intro = QLabel(
            "Перед вами интерактивная карта Тверской области — пространство, "
            "где звучит живая карельская речь."
        )
        intro.setWordWrap(True)
        intro.setAlignment(Qt.AlignCenter)
        intro.setStyleSheet("color: white;")
        self.card_layout.addWidget(intro)
        self._track_font(intro, 20, margin_bottom=12)

        # --- Наушники ---
        headphones_card = self._make_action_card()
        row = QHBoxLayout(headphones_card)
        self._track_layout(row, (20, 20, 20, 20), 16)

        icon = QSvgWidget(self._asset("info", "headphones.svg"))
        icon.setStyleSheet("background: transparent;")
        row.addWidget(icon, alignment=Qt.AlignCenter)
        self._track_svg(icon, 36)

        text = QLabel("Наденьте наушники")
        text.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        text.setWordWrap(True)
        text.setStyleSheet("color: white;")
        row.addWidget(text, stretch=1)
        self._track_font(text, 19, bold=True)
        self.card_layout.addWidget(headphones_card)

        # --- Жесты карты ---
        gestures_card = self._make_action_card()
        outer = QVBoxLayout(gestures_card)
        self._track_layout(outer, (20, 20, 20, 20), 20)

        row2 = QHBoxLayout()
        self._track_layout(row2, None, 16)

        icon2 = QSvgWidget(self._asset("map", "point.svg"))
        icon2.setStyleSheet("background: transparent;")
        row2.addWidget(icon2, alignment=Qt.AlignCenter)
        self._track_svg(icon2, 36)

        text2 = QLabel("Перемещайтесь по карте, используя жесты")
        text2.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        text2.setWordWrap(True)
        text2.setStyleSheet("color: white;")
        row2.addWidget(text2, stretch=1)
        self._track_font(text2, 19, bold=True)
        outer.addLayout(row2)

        icons_row = QHBoxLayout()
        self._track_layout(icons_row, None, 24)
        for svg_name, caption in (
            ("one-finger-move.svg", "Перемещение"),
            ("pinch_close.svg", "Приближение"),
            ("pinch_open.svg", "Отдаление"),
        ):
            icons_row.addWidget(self._make_gesture_column(svg_name, caption), stretch=1)
        outer.addLayout(icons_row)
        self.card_layout.addWidget(gestures_card)

        # --- Выбор точки ---
        select_card = self._make_action_card()
        outer = QVBoxLayout(select_card)
        self._track_layout(outer, (20, 20, 20, 20), 20)
        self._add_marker_row(outer, active=False, title_text="Выбирайте точку на карте")

        gestures_row = QHBoxLayout()
        self._track_layout(gestures_row, None, 24)
        for svg_name, caption in (
            ("one_finger_double_touch.svg", "Двойное касание"),
            ("one_finger_hold.svg", "Удержание"),
        ):
            gestures_row.addWidget(self._make_gesture_column(svg_name, caption), stretch=1)
        outer.addLayout(gestures_row)
        self.card_layout.addWidget(select_card)

        # --- Проигрыватель ---
        player_card = self._make_action_card()
        row = QHBoxLayout(player_card)
        self._track_layout(row, (20, 20, 20, 20), 16)

        marker = make_mini_marker(active=True, radius=32)
        row.addWidget(marker, alignment=Qt.AlignCenter)
        self._marker_labels.append((marker, True, 32))

        text = QLabel("Откроется проигрыватель и автоматически начнёт воспроизведение")
        text.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        text.setWordWrap(True)
        text.setStyleSheet("color: white;")
        row.addWidget(text, stretch=1)
        self._track_font(text, 19, bold=True)
        self.card_layout.addWidget(player_card)

        # --- Footer: TouchDot по центру, лого+QR на той же строке справа ---
        self._footer_widget = QWidget()
        self._footer_widget.setStyleSheet("background: transparent;")
        footer_stack = QStackedLayout(self._footer_widget)
        footer_stack.setStackingMode(QStackedLayout.StackAll)

        dot_layer = QWidget()
        dot_layer.setStyleSheet("background: transparent;")
        dot_v = QVBoxLayout(dot_layer)
        dot_v.setContentsMargins(0, 0, 0, 0)
        dot_h = QHBoxLayout()
        dot_h.setContentsMargins(0, 0, 0, 0)
        self.touch_dot = TouchDot(size=14)
        self.touch_dot.clicked.connect(self.hide)
        dot_v.addStretch(1)
        dot_h.addStretch(1)
        dot_h.addWidget(self.touch_dot, alignment=Qt.AlignCenter)
        dot_h.addStretch(1)
        dot_v.addLayout(dot_h)
        dot_v.addStretch(1)

        logo_layer = QWidget()
        logo_layer.setStyleSheet("background: transparent;")
        self._logo_row_layout = QHBoxLayout(logo_layer)
        self._logo_row_layout.setContentsMargins(0, 0, 0, 0)

        logo_column = QWidget()
        logo_column.setStyleSheet("background: transparent;")
        col_layout = QVBoxLayout(logo_column)
        self._track_layout(col_layout, (0, 0, 0, 0), 6)

        self._logo_label = QLabel()
        self._logo_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._logo_pixmap_original = QPixmap(self._asset("info", "vepkar_logo.png"))

        qr = QSvgWidget(self._asset("info", "dictorpus.qr.svg"))
        col_layout.addWidget(self._logo_label, alignment=Qt.AlignRight)
        col_layout.addWidget(qr, alignment=Qt.AlignRight)
        self._track_svg(qr, 64)

        self._logo_row_layout.addStretch(1)
        self._logo_row_layout.addWidget(logo_column, alignment=Qt.AlignRight | Qt.AlignVCenter)

        footer_stack.addWidget(dot_layer)
        footer_stack.addWidget(logo_layer)
        self.card_layout.addWidget(self._footer_widget)

        # --- Подпись (ширина блока = ширина текста, лого выравнивается по её правому краю) ---
        self._cta_block = QWidget()
        self._cta_block.setStyleSheet("background: transparent;")
        cta_block_layout = QVBoxLayout(self._cta_block)
        self._track_layout(cta_block_layout, (0, 0, 0, 0), 0)

        self.cta_label = QLabel(
            "Карта подготовлена на основе материалов "
            "<b>Открытого корпуса вепсского и карельского языков</b>"
        )
        self.cta_label.setAlignment(Qt.AlignCenter)
        self.cta_label.setStyleSheet(
            "font-family: 'Courier New', monospace; "
            "color: rgba(255, 255, 255, 0.75); background: transparent;"
        )
        cta_block_layout.addWidget(self.cta_label, alignment=Qt.AlignHCenter)
        self._track_font(self.cta_label, 18)

        self.card_layout.addWidget(self._cta_block, alignment=Qt.AlignHCenter)

    def _apply_scale(self, scale: float) -> None:
        self._scale = max(MIN_SCALE, scale)
        s = self._scale

        for layout, margins, spacing in self._layouts:
            if margins is not None:
                l, t, r, b = margins
                layout.setContentsMargins(scaled(l, s), scaled(t, s), scaled(r, s), scaled(b, s))
            layout.setSpacing(scaled(spacing, s))

        radius_card = scaled(20, s)
        radius_action = scaled(14, s)
        border = max(1, scaled(2, s))

        self.card.setStyleSheet(f"""
            #infoCard {{
                background: rgba(43, 43, 43, 191);
                color: white;
                border-radius: {radius_card}px;
                border: {border}px solid rgba(240, 240, 240, 180);
            }}
            QLabel {{
                background: transparent;
            }}
        """)

        for card in self._action_cards:
            card.setStyleSheet(f"""
                #actionCard {{
                    background: rgba(255, 255, 255, 0.08);
                    border: 1px solid rgba(255, 255, 255, 0.18);
                    border-radius: {radius_action}px;
                }}
            """)

        for label, base_px, bold, margin_bottom in self._font_labels:
            px = scaled(base_px, s, minimum=12)
            if label is self.cta_label:
                label.setStyleSheet(
                    f"font-family: 'Courier New', monospace; "
                    f"font-size: {px}px; "
                    f"color: rgba(255, 255, 255, 0.75); background: transparent;"
                )
                continue
            weight = "700" if bold else "400"
            margin = f"margin-bottom: {scaled(margin_bottom, s)}px;" if margin_bottom else ""
            line_height = "line-height: 150%;" if base_px == 20 else ""
            label.setStyleSheet(
                f"font-size: {px}px; "
                f"font-weight: {weight}; color: white; {line_height} {margin}"
            )

        for widget, base_size in self._svg_icons:
            size = scaled(base_size, s)
            widget.setFixedSize(size, size)

        for label, active, base_radius in self._marker_labels:
            radius = scaled(base_radius, s)
            updated = make_mini_marker(active=active, radius=radius)
            label.setPixmap(updated.pixmap())
            sz = updated.width()
            label.setFixedSize(sz, sz)

        if self.touch_dot:
            self.touch_dot.rescale(scaled(14, s, minimum=8))

        if self._logo_label and self._logo_pixmap_original and not self._logo_pixmap_original.isNull():
            logo_h = scaled(36, s)
            self._logo_label.setPixmap(
                self._logo_pixmap_original.scaledToHeight(logo_h, Qt.SmoothTransformation)
            )

    def _update_layout_scale(self) -> None:
        if not self.parent():
            return

        parent_w = self.parent().width()
        parent_h = self.parent().height()
        avail_w, avail_h, margin_x, margin_y = available_size(parent_w, parent_h)

        scale = kiosk_scale(avail_w, avail_h)
        self._apply_scale(scale)

        card_w = min(
            scaled(CARD_REF_WIDTH, scale),
            int(avail_w * CARD_MAX_SCREEN_RATIO),
        )
        self.card.setFixedWidth(card_w)
        self.card.setMaximumHeight(avail_h)
        self.card.setMinimumHeight(0)
        self.card.adjustSize()

        if self.card.height() > avail_h:
            scale *= avail_h / self.card.height()
            self._apply_scale(scale)
            card_w = min(
                scaled(CARD_REF_WIDTH, scale),
                int(avail_w * CARD_MAX_SCREEN_RATIO),
            )
            self.card.setFixedWidth(card_w)
            self.card.setMaximumHeight(avail_h)
            self.card.adjustSize()

        self._root_layout.setContentsMargins(margin_x, margin_y, margin_x, margin_y)

        self._sync_cta_block_width()

    def _sync_cta_block_width(self) -> None:
        """Ширина подписи; правый край лого/QR совпадает с правым краем текста."""
        if not self._cta_block or not self.cta_label or not self._logo_row_layout:
            return

        self.cta_label.adjustSize()
        text_w = self.cta_label.sizeHint().width()
        logo_w = scaled(64, self._scale)
        block_w = max(text_w, logo_w)
        self._cta_block.setFixedWidth(block_w)

        margins = self.card_layout.contentsMargins()
        inner_w = self.card.width() - margins.left() - margins.right()
        side_gutter = max(0, (inner_w - block_w) // 2)
        self._logo_row_layout.setContentsMargins(0, 0, side_gutter, 0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_layout_scale()

    def showEvent(self, event):
        super().showEvent(event)
        self._update_layout_scale()
