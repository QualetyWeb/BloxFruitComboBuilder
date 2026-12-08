from __future__ import annotations

import json
import math
import re

from PySide6.QtCore import QPoint, QRect, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import (
    QColor, QDesktopServices, QDrag, QFont, QKeySequence, QMouseEvent, QPainter,
    QPixmap, QShortcut,
)
from PySide6.QtWidgets import (
    QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPushButton, QScrollArea, QStackedLayout, QStackedWidget, QVBoxLayout,
    QWidget, QProgressBar,
)

from .catalog import CATEGORIES, CatalogClient, CatalogItem
from .combo_engine import ComboMove, ComboSuggestion, build_combo_results
from .combo_library import WikiComboLibrary
from .paths import data_folder_is_fallback, user_data_dir
from .version import __version__


COLORS = {
    "bg": "#101115", "panel": "#17191e", "panel2": "#1d2026", "panel3": "#24272f",
    "border": "#30333b", "text": "#f1f2f4", "muted": "#969aa5", "subtle": "#6e737e",
    "accent": "#c8cbd3", "accent_hover": "#e2e4e9", "red": "#d56d72",
}


def card_style(hover: bool = False) -> str:
    return f"""
        QFrame {{ background: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 14px; }}
        QFrame#hoverCard:hover {{ background: {COLORS['panel2']}; border-color: #555a65; }}
    """


class CatalogWorker(QThread):
    progress = Signal(str, int)
    finished_catalog = Signal(object, bool, str)

    def __init__(self, client: CatalogClient) -> None:
        super().__init__()
        self.client = client

    def run(self) -> None:
        items = self.client.load_local_catalog()
        online = False
        message = ""
        try:
            items, online, message = self.client.refresh(
                lambda text, percent: self._report(text, int(percent * 0.58))
            )
        except Exception as error:  # keep the desktop usable if a wiki response changes shape
            message = f"Wiki refresh failed · showing local backup ({error})"
            self._report("Using the local icon backup…", 58)

        try:
            combo_result = WikiComboLibrary().download_if_needed(
                lambda text, percent: self._report(text, 58 + int(percent * 0.42))
            )
            message = f"{message} · {combo_result.message}" if message else combo_result.message
        except Exception as error:
            message = f"{message} · combo library refresh failed ({error})" if message else f"Combo library refresh failed ({error})"
            self._report("Keeping the available local combo cache…", 100)

        self._report("Startup data ready", 100)
        self.finished_catalog.emit(items, online, message)

    def _report(self, message: str, percent: int) -> None:
        self.progress.emit(message, percent)


class ComboSearchWorker(QThread):
    results_ready = Signal(object, str)

    def __init__(self, selected: dict[str, str], main_mode: str | None = None) -> None:
        super().__init__()
        self.selected = selected
        self.main_mode = main_mode

    def run(self) -> None:
        try:
            self.results_ready.emit(build_combo_results(self.selected, self.main_mode), "")
        except Exception as error:
            self.results_ready.emit({}, str(error))


class StartupWindow(QWidget):
    def __init__(self, local_items: list[CatalogItem]) -> None:
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setFixedSize(500, 320)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(1, 1, 1, 1)
        shell = QFrame()
        shell.setStyleSheet("QFrame { background:#15171c; border:1px solid #343740; border-radius:18px; }")
        outer.addWidget(shell)
        layout = QVBoxLayout(shell)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(0)

        brand = QHBoxLayout()
        mark = QLabel("B")
        mark.setFixedSize(38, 38)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setStyleSheet("background:#e7e9ed; color:#111318; border-radius:11px; font-size:22px; font-weight:800;")
        brand.addWidget(mark)
        brand.addSpacing(11)
        brand_text = QVBoxLayout()
        brand_title = QLabel("BLOX FRUITS")
        brand_title.setStyleSheet("color:#eef0f3; font-size:12px; font-weight:800; letter-spacing:2px; border:0;")
        brand_sub = QLabel("COMBO CREATOR")
        brand_sub.setStyleSheet("color:#7f8490; font-size:10px; font-weight:700; letter-spacing:1.5px; border:0;")
        brand_text.addWidget(brand_title)
        brand_text.addWidget(brand_sub)
        brand.addLayout(brand_text)
        brand.addStretch()
        layout.addLayout(brand)

        layout.addSpacing(26)
        self.headline = QLabel("Preparing your workspace")
        self.headline.setStyleSheet("color:#f1f2f4; font-size:21px; font-weight:700; border:0;")
        self.caption = QLabel("Checking local icons and saved combos, then downloading anything missing.")
        self.caption.setWordWrap(True)
        self.caption.setStyleSheet("color:#989ca7; font-size:12px; border:0; margin-top:6px;")
        layout.addWidget(self.headline)
        layout.addWidget(self.caption)
        layout.addSpacing(26)

        self.progress_label = QLabel("Loading local catalog…")
        self.progress_label.setStyleSheet("color:#d7d9de; font-size:11px; border:0;")
        layout.addWidget(self.progress_label)
        layout.addSpacing(9)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(4 if local_items else 0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(7)
        self.progress_bar.setStyleSheet("QProgressBar { background:#292c33; border:0; border-radius:3px; } QProgressBar::chunk { background:#c9ccd3; border-radius:3px; }")
        layout.addWidget(self.progress_bar)
        layout.addStretch()

        self.backup_label = QLabel(
            f"LOCAL BACKUP READY  ·  {sum(bool(item.image_path) for item in local_items)} ICONS"
            if any(item.image_path for item in local_items)
            else (f"LOCAL ROSTER READY  ·  {len(local_items)} ITEMS" if local_items else "FIRST RUN  ·  CREATING LOCAL BACKUP")
        )
        self.backup_label.setStyleSheet("color:#747985; font-size:9px; font-weight:700; letter-spacing:1px; border:0;")
        layout.addWidget(self.backup_label)

    def update_progress(self, message: str, percent: int) -> None:
        self.progress_label.setText(message)
        self.progress_bar.setValue(max(0, min(100, percent)))


class SlotCard(QFrame):
    activated = Signal(str)
    toggle_requested = Signal(str)
    item_dropped = Signal(str, object)

    def __init__(self, category: str, index: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.category = category
        self.enabled = True
        self.item: CatalogItem | None = None
        self.setObjectName("slotCard")
        self.setAcceptDrops(True)
        self.setMinimumHeight(108)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Click to browse this category · right-click to include or exclude this slot")
        self._selected = False

        stack = QStackedLayout(self)
        stack.setStackingMode(QStackedLayout.StackingMode.StackAll)
        self.content = QFrame()
        self.content.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.content.setStyleSheet("background:transparent; border:0;")
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(15, 12, 15, 12)
        content_layout.setSpacing(7)

        top = QHBoxLayout()
        self.number = QLabel(f"0{index}")
        self.number.setStyleSheet("color:#858a95; font-size:10px; font-weight:800; border:0;")
        self.category_label = QLabel(category.upper())
        self.category_label.setStyleSheet("color:#a7abb4; font-size:9px; font-weight:800; letter-spacing:1px; border:0;")
        self.state_label = QLabel("REQUIRED")
        self.state_label.setStyleSheet("color:#717681; font-size:8px; font-weight:800; letter-spacing:.7px; border:0;")
        top.addWidget(self.number)
        top.addSpacing(5)
        top.addWidget(self.category_label)
        top.addStretch()
        top.addWidget(self.state_label)
        content_layout.addLayout(top)

        body = QHBoxLayout()
        body.setSpacing(12)
        self.icon = QLabel("＋")
        self.icon.setFixedSize(54, 54)
        self.icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon.setStyleSheet("color:#8c919d; background:#22252c; border:1px solid #343841; border-radius:12px; font-size:24px; font-weight:300;")
        text_col = QVBoxLayout()
        text_col.setSpacing(3)
        self.item_name = QLabel("Choose an item")
        self.item_name.setStyleSheet("color:#d8dae0; font-size:13px; font-weight:650; border:0;")
        self.item_hint = QLabel("Drop an icon here")
        self.item_hint.setStyleSheet("color:#777c87; font-size:10px; border:0;")
        text_col.addStretch()
        text_col.addWidget(self.item_name)
        text_col.addWidget(self.item_hint)
        text_col.addStretch()
        body.addWidget(self.icon)
        body.addLayout(text_col, 1)
        content_layout.addLayout(body, 1)
        stack.addWidget(self.content)

        self.disabled_overlay = QLabel("×", self)
        self.disabled_overlay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.disabled_overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.disabled_overlay.setStyleSheet("color:#f0adb0; background:rgba(10,11,14,205); border:1px solid #6c4145; border-radius:13px; font-size:64px; font-weight:300;")
        stack.addWidget(self.disabled_overlay)
        self.disabled_overlay.hide()
        self.refresh_style()

    def set_item(self, item: CatalogItem | None) -> None:
        self.item = item
        if item is None:
            self.item_name.setText("Choose an item")
            self.item_hint.setText("Drop an icon here")
            self.icon.setPixmap(QPixmap())
            self.icon.setText("＋")
            self.icon.setStyleSheet("color:#8c919d; background:#22252c; border:1px solid #343841; border-radius:12px; font-size:24px; font-weight:300;")
        else:
            self.item_name.setText(item.name)
            self.item_hint.setText("Click to change selection")
            self.icon.setText("")
            pixmap = QPixmap(item.image_path) if item.image_path else QPixmap()
            if not pixmap.isNull():
                self.icon.setPixmap(pixmap.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.icon.setStyleSheet("background:#22252c; border:1px solid #343841; border-radius:12px;")
            else:
                self.icon.setText(item.name[:1].upper())
                self.icon.setStyleSheet("color:#e1e3e8; background:#292c34; border:1px solid #3b3e47; border-radius:12px; font-size:23px; font-weight:700;")
        self.refresh_style()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        self.state_label.setText("REQUIRED" if enabled else "EXCLUDED")
        self.state_label.setStyleSheet(
            f"color:{'#717681' if enabled else '#d58e92'}; font-size:8px; font-weight:800; letter-spacing:.7px; border:0;"
        )
        self.disabled_overlay.setGeometry(self.rect())
        self.disabled_overlay.setVisible(not enabled)
        (self.content if enabled else self.disabled_overlay).raise_()
        self.refresh_style()

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        self.refresh_style()

    def refresh_style(self) -> None:
        border = "#666b76" if self._selected else COLORS["border"]
        bg = "#202229" if self._selected else COLORS["panel"]
        self.setStyleSheet(f"QFrame#slotCard {{ background:{bg}; border:1px solid {border}; border-radius:14px; }} QFrame#slotCard:hover {{ border-color:#575c67; background:#1b1d23; }}")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.disabled_overlay.setGeometry(self.rect())

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.RightButton:
            self.toggle_requested.emit(self.category)
            event.accept()
            return
        if event.button() == Qt.MouseButton.LeftButton:
            self.activated.emit(self.category)
            event.accept()
            return
        super().mousePressEvent(event)

    def dragEnterEvent(self, event) -> None:
        item = self._decode_drag(event)
        if self.enabled and item and item.get("category") == self.category:
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        self.dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        item = self._decode_drag(event)
        if self.enabled and item and item.get("category") == self.category:
            self.item_dropped.emit(self.category, item)
            event.acceptProposedAction()
        else:
            event.ignore()

    @staticmethod
    def _decode_drag(event) -> dict | None:
        mime = event.mimeData()
        if not mime.hasFormat("application/x-blox-combo-item"):
            return None
        try:
            return json.loads(bytes(mime.data("application/x-blox-combo-item")).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None


class ItemTile(QFrame):
    clicked = Signal(object)

    def __init__(self, item: CatalogItem, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.item = item
        self.setObjectName("itemTile")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(144, 154)
        self.setToolTip(item.name)
        self._press_position: QPoint | None = None
        self.setStyleSheet("QFrame#itemTile { background:#191b21; border:1px solid #2e3139; border-radius:12px; } QFrame#itemTile:hover { background:#24272f; border-color:#666b76; }")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 11, 10, 10)
        layout.setSpacing(8)
        self.image = QLabel()
        self.image.setFixedSize(70, 70)
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.image.setStyleSheet("color:#e5e7eb; background:#24272e; border:1px solid #383b44; border-radius:14px; font-size:28px; font-weight:700;")
        pixmap = QPixmap(item.image_path) if item.image_path else QPixmap()
        if not pixmap.isNull():
            self.image.setPixmap(pixmap.scaled(60, 60, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.image.setText(item.name[:1].upper())
        layout.addWidget(self.image, 0, Qt.AlignmentFlag.AlignHCenter)
        label = QLabel(item.name)
        label.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        label.setWordWrap(True)
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        label.setMaximumHeight(34)
        label.setStyleSheet("color:#d5d7dd; font-size:10px; font-weight:600; background:transparent; border:0;")
        layout.addWidget(label)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_position = event.position().toPoint()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._press_position is not None and event.buttons() & Qt.MouseButton.LeftButton:
            if (event.position().toPoint() - self._press_position).manhattanLength() >= QApplication.startDragDistance():
                self._start_drag()
                self._press_position = None
                return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._press_position is not None:
            self.clicked.emit(self.item)
            self._press_position = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _start_drag(self) -> None:
        drag = QDrag(self)
        mime = self._create_mime_data()
        drag.setMimeData(mime)
        pixmap = QPixmap(self.size())
        pixmap.fill(QColor("#292c34"))
        painter = QPainter(pixmap)
        painter.setPen(QColor("#e7e9ed"))
        painter.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        painter.drawText(QRect(8, 8, self.width() - 16, self.height() - 16), Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self.item.name)
        painter.end()
        drag.setPixmap(pixmap)
        drag.setHotSpot(QPoint(18, 18))
        drag.exec(Qt.DropAction.CopyAction)

    def _create_mime_data(self):
        from PySide6.QtCore import QMimeData
        mime = QMimeData()
        mime.setData("application/x-blox-combo-item", json.dumps({
            "category": self.item.category,
            "name": self.item.name,
        }).encode("utf-8"))
        return mime


class ClickableResultHeader(QFrame):
    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("resultHeader")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(
            "QFrame#resultHeader { background:transparent; border:1px solid transparent; border-radius:9px; }"
            "QFrame#resultHeader:hover { background:#1e2026; border-color:#343740; }"
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return
        super().mousePressEvent(event)


class ComboResultCard(QFrame):
    expanded_changed = Signal(object, bool)

    def __init__(
        self,
        suggestion: ComboSuggestion,
        catalog_items: dict[tuple[str, str], CatalogItem],
        index: int,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.suggestion = suggestion
        self.setObjectName("comboResultCard")
        self.setStyleSheet(
            "QFrame#comboResultCard { background:#17191e; border:1px solid #30333b; border-radius:13px; }"
        )
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 10, 12, 10)
        outer.setSpacing(0)

        self._expanded = False
        self.header = ClickableResultHeader(self)
        header = QHBoxLayout(self.header)
        header.setContentsMargins(7, 4, 7, 4)
        header.setSpacing(10)
        self.chevron = QLabel("›")
        self.chevron.setFixedWidth(18)
        self.chevron.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chevron.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.chevron.setStyleSheet("color:#aeb2bb; font-size:22px; background:transparent; border:0;")
        header.addWidget(self.chevron)
        heading_column = QVBoxLayout()
        heading_column.setSpacing(3)
        self.title_label = QLabel(f"{index:02d}  {suggestion.title}")
        self.title_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.title_label.setStyleSheet("color:#eff0f3; font-size:12px; font-weight:750; background:transparent; border:0;")
        item_names: list[str] = []
        for move in suggestion.moves:
            if move.item_name not in item_names:
                item_names.append(move.item_name)
        self.summary_label = QLabel(
            "  /  ".join(item_names[:4]) + ("  /  …" if len(item_names) > 4 else "")
        )
        self.summary_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.summary_label.setStyleSheet("color:#8e939e; font-size:10px; background:transparent; border:0;")
        heading_column.addWidget(self.title_label)
        heading_column.addWidget(self.summary_label)
        header.addLayout(heading_column, 1)

        icon_strip = QWidget()
        icon_strip.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        icon_layout = QHBoxLayout(icon_strip)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(4)
        seen_items: set[tuple[str, str]] = set()
        for move in suggestion.moves:
            item_identity = (move.category, move.item_key)
            if item_identity in seen_items:
                continue
            seen_items.add(item_identity)
            icon = QLabel()
            icon.setFixedSize(27, 27)
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon.setToolTip(move.item_name)
            icon.setStyleSheet("color:#e2e4e9; background:#292c33; border:1px solid #383b44; border-radius:7px; font-size:12px; font-weight:700;")
            item = catalog_items.get((move.category, move.item_key))
            icon_path = item.image_path if item else ""
            pixmap = QPixmap(icon_path) if icon_path else QPixmap()
            if not pixmap.isNull():
                icon.setPixmap(pixmap.scaled(22, 22, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            else:
                icon.setText(move.item_name[:1].upper())
            icon_layout.addWidget(icon)
        header.addWidget(icon_strip)

        self.length_badge = QLabel(f"{len(suggestion.moves)} MOVES")
        self.length_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.length_badge.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.length_badge.setStyleSheet("color:#d2d5dc; background:#292c33; border:1px solid #3b3f48; border-radius:8px; padding:5px 8px; font-size:8px; font-weight:850; letter-spacing:.5px;")
        header.addWidget(self.length_badge)
        badges: list[str] = []
        if suggestion.difficulty:
            badges.append(suggestion.difficulty.upper())
        if suggestion.kind == "generated":
            if suggestion.item_switches is not None:
                switch_label = "SWITCH" if suggestion.item_switches == 1 else "SWITCHES"
                badges.append(f"{suggestion.item_switches} {switch_label}")
            badges.append("CANDIDATE")
        elif suggestion.kind == "similar":
            badges.append("ALTERNATE GEAR")
        else:
            badges.append("WIKI")
        self.badge = QLabel("  ·  ".join(badges))
        if suggestion.kind == "generated" and suggestion.item_switches is not None:
            self.badge.setToolTip(
                f"{suggestion.difficulty} difficulty · {suggestion.item_switches} item switch(es) between adjacent moves"
            )
        self.badge.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.badge.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.badge.setStyleSheet("color:#aab0bd; background:#22252c; border:1px solid #343841; border-radius:8px; padding:5px 8px; font-size:8px; font-weight:800; letter-spacing:.4px;")
        header.addWidget(self.badge)
        self.header.clicked.connect(self._toggle_expanded)
        outer.addWidget(self.header)

        self.body = QWidget()
        self.body.setStyleSheet("background:transparent; border:0;")
        body_layout = QVBoxLayout(self.body)
        body_layout.setContentsMargins(29, 12, 5, 2)
        body_layout.setSpacing(7)
        body_layout.addWidget(self._move_rows(suggestion.moves, catalog_items))
        if suggestion.notes and suggestion.kind != "generated":
            notes = QLabel(suggestion.notes)
            notes.setWordWrap(True)
            notes.setStyleSheet("color:#858b96; font-size:10px; background:transparent; border:0; padding:2px 0;")
            body_layout.addWidget(notes)
        if suggestion.raw_text and suggestion.kind != "generated":
            raw = QLabel("Wiki route: " + suggestion.raw_text)
            raw.setWordWrap(True)
            raw.setStyleSheet("color:#777d88; font-size:9px; background:transparent; border:0; padding:2px 0;")
            body_layout.addWidget(raw)
        if suggestion.source_urls:
            link = suggestion.source_urls[0]
            suffix = f"  (+{len(suggestion.source_urls) - 1} duplicate source pages)" if len(suggestion.source_urls) > 1 else ""
            source = QLabel(f'<a href="{link}">Open wiki combo page ↗</a>{suffix}')
            source.setOpenExternalLinks(True)
            source.setStyleSheet("color:#aab2c1; font-size:9px; background:transparent; border:0; padding:2px 0;")
            body_layout.addWidget(source)
        outer.addWidget(self.body)
        self.body.hide()

    def _move_rows(self, moves, catalog_items: dict[tuple[str, str], CatalogItem]) -> QWidget:
        rows: list[tuple[ComboMove, list[ComboMove]]] = []
        for move in moves:
            if rows and rows[-1][0].category == move.category and rows[-1][0].item_key == move.item_key:
                rows[-1][1].append(move)
            else:
                rows.append((move, [move]))
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        for first, group_moves in rows:
            row = QFrame()
            row.setStyleSheet("QFrame { background:#1e2026; border:1px solid #2e3138; border-radius:9px; }")
            line = QHBoxLayout(row)
            line.setContentsMargins(7, 5, 9, 5)
            line.setSpacing(9)
            image = QLabel()
            image.setFixedSize(34, 34)
            image.setAlignment(Qt.AlignmentFlag.AlignCenter)
            image.setStyleSheet("color:#e2e4e9; background:#292c33; border:1px solid #383b44; border-radius:8px; font-size:15px; font-weight:700;")
            item = catalog_items.get((first.category, first.item_key))
            icon_path = item.image_path if item else ""
            pixmap = QPixmap(icon_path) if icon_path else QPixmap()
            if not pixmap.isNull():
                image.setPixmap(pixmap.scaled(29, 29, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            else:
                image.setText(first.item_name[:1].upper())
            image.setToolTip(first.item_name)
            line.addWidget(image)
            name = QLabel(first.item_name)
            name.setStyleSheet("color:#d9dce2; font-size:11px; font-weight:650; background:transparent; border:0;")
            line.addWidget(name)
            line.addStretch()
            for move in group_moves:
                key = QLabel(move.move_key.upper())
                key.setAlignment(Qt.AlignmentFlag.AlignCenter)
                key.setFixedSize(27, 24)
                move_name = move.characteristics.get("display_name")
                key.setToolTip(f"{move_name} · {move.move_key.upper()}" if move_name else f"Move {move.move_key.upper()}")
                key.setStyleSheet("color:#f0f1f4; background:#30333b; border:1px solid #434751; border-radius:6px; font-size:9px; font-weight:800;")
                line.addWidget(key)
            layout.addWidget(row)
        return container

    def _toggle_expanded(self) -> None:
        self.set_expanded(not self._expanded)

    def set_expanded(self, expanded: bool) -> None:
        if self._expanded == expanded:
            return
        self._expanded = expanded
        self.body.setVisible(expanded)
        self.chevron.setText("⌄" if expanded else "›")
        self.expanded_changed.emit(self, expanded)


class MainWindow(QMainWindow):
    RESIZE_MARGIN = 7

    def __init__(self, items: list[CatalogItem]) -> None:
        super().__init__()
        self.setWindowTitle("Blox Fruits Combo Creator")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setMinimumSize(980, 680)
        self.resize(1120, 770)
        self.setStyleSheet(f"QMainWindow {{ background:{COLORS['bg']}; }}")
        self.catalog: dict[str, list[CatalogItem]] = {category: [] for category, _ in CATEGORIES}
        self.slots: dict[str, SlotCard] = {}
        self.main_mode: str | None = None
        self.main_mode_buttons: dict[str, QPushButton] = {}
        self.active_category = CATEGORIES[0][0]
        self._drag_window_position: QPoint | None = None
        self._maximized_before = False
        self._combo_worker: ComboSearchWorker | None = None
        self._open_result_card: ComboResultCard | None = None
        self._results_mode = False
        self.set_catalog(items)
        self._build_ui()
        self._install_shortcuts()
        self.set_connection_state(False, "Starting wiki refresh…")

    def _build_ui(self) -> None:
        base = QWidget()
        base.setObjectName("base")
        base.setStyleSheet(f"QWidget#base {{ background:{COLORS['bg']}; }}")
        self.setCentralWidget(base)
        root = QVBoxLayout(base)
        root.setContentsMargins(1, 1, 1, 1)
        root.setSpacing(0)

        self.titlebar = self._make_titlebar()
        root.addWidget(self.titlebar)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 16)
        content_layout.setSpacing(11)
        root.addWidget(content, 1)

        header = QHBoxLayout()
        header_left = QVBoxLayout()
        title = QLabel("Combo Builder")
        title.setStyleSheet("color:#f1f2f4; font-size:23px; font-weight:700; letter-spacing:-.3px;")
        header_left.addWidget(title)
        header.addLayout(header_left)
        header.addStretch()
        self.refresh_badge = QLabel("●  CHECKING WIKI")
        self.refresh_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.refresh_badge.setStyleSheet("color:#b4b7bf; background:#1d2026; border:1px solid #343740; border-radius:10px; padding:8px 11px; font-size:9px; font-weight:800; letter-spacing:.6px;")
        header.addWidget(self.refresh_badge, 0, Qt.AlignmentFlag.AlignTop)
        self.data_folder_button = QPushButton("DATA FOLDER" if not data_folder_is_fallback() else "DATA FOLDER (BACKUP)")
        self.data_folder_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.data_folder_button.setToolTip(
            f"Open {user_data_dir()}"
            + ("\nThe app folder was not writable; using a backup location." if data_folder_is_fallback() else "")
        )
        self.data_folder_button.setStyleSheet("""
            QPushButton { color:#9ba0aa; background:transparent; border:1px solid #343740;
                          border-radius:10px; padding:8px 10px; font-size:9px;
                          font-weight:800; letter-spacing:.6px; }
            QPushButton:hover { color:#f1f2f4; border-color:#686d78; background:#1d2026; }
        """)
        self.data_folder_button.clicked.connect(self.open_data_folder)
        header.addWidget(self.data_folder_button, 0, Qt.AlignmentFlag.AlignTop)
        content_layout.addLayout(header)

        podium = QFrame()
        podium.setStyleSheet(f"QFrame {{ background:{COLORS['panel']}; border:1px solid {COLORS['border']}; border-radius:17px; }}")
        podium_layout = QVBoxLayout(podium)
        podium_layout.setContentsMargins(14, 10, 14, 12)
        podium_layout.setSpacing(8)
        podium_head = QHBoxLayout()
        podium_title = QLabel("YOUR LOADOUT")
        podium_title.setStyleSheet("color:#d8dae0; font-size:10px; font-weight:800; letter-spacing:1.4px; border:0;")
        podium_hint = QLabel("Drop gear into each active slot · right-click a slot to exclude it")
        podium_hint.setStyleSheet("color:#777c87; font-size:10px; border:0;")
        podium_head.addWidget(podium_title)
        podium_head.addStretch()
        podium_head.addWidget(podium_hint)
        podium_layout.addLayout(podium_head)

        focus_row = QHBoxLayout()
        focus_row.setSpacing(7)
        focus_label = QLabel("MAIN STAT FOCUS")
        focus_label.setStyleSheet("color:#858a95; font-size:8px; font-weight:800; letter-spacing:1px; border:0;")
        focus_row.addWidget(focus_label)
        focus_row.addSpacing(4)
        mode_hints = {
            "Fruit Main": "Use 2–4 fruit moves and at least 2 fighting-style moves; prefer 1–2 sword moves and about 1 gun move.",
            "Sword Main": "Use both sword moves and at least 2 fighting-style moves.",
            "Gun Main": "Use both gun moves and at least 2 fighting-style moves.",
        }
        for mode in ("Fruit Main", "Sword Main", "Gun Main"):
            button = QPushButton(mode)
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFixedHeight(28)
            button.setMinimumWidth(104)
            button.setToolTip(mode_hints[mode])
            button.clicked.connect(lambda _checked=False, selected_mode=mode: self._select_main_mode(selected_mode))
            self.main_mode_buttons[mode] = button
            focus_row.addWidget(button)
        focus_row.addStretch()
        podium_layout.addLayout(focus_row)
        slot_row = QHBoxLayout()
        slot_row.setSpacing(9)
        for index, (category, _) in enumerate(CATEGORIES, 1):
            slot = SlotCard(category, index)
            slot.activated.connect(self.activate_category)
            slot.toggle_requested.connect(self.toggle_slot)
            slot.item_dropped.connect(self.assign_dropped_item)
            self.slots[category] = slot
            slot_row.addWidget(slot, 1)
        podium_layout.addLayout(slot_row)
        content_layout.addWidget(podium)

        library_header = QHBoxLayout()
        self.library_title = QLabel("FIGHTING STYLE LIBRARY")
        self.library_title.setStyleSheet("color:#dbdde2; font-size:10px; font-weight:800; letter-spacing:1.4px;")
        self.item_count = QLabel("")
        self.item_count.setStyleSheet("color:#777c87; font-size:10px;")
        library_header.addWidget(self.library_title)
        library_header.addSpacing(9)
        library_header.addWidget(self.item_count)
        self.back_to_library = QPushButton("←  Browse items")
        self.back_to_library.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_to_library.setFixedHeight(31)
        self.back_to_library.setStyleSheet("QPushButton { color:#b7bbc4; background:#1b1d23; border:1px solid #363941; border-radius:8px; padding:0 10px; font-size:9px; font-weight:700; } QPushButton:hover { color:#fff; border-color:#686d78; }")
        self.back_to_library.clicked.connect(self._show_item_library)
        self.back_to_library.hide()
        library_header.addWidget(self.back_to_library)
        library_header.addStretch()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search this library…")
        self.search.setClearButtonEnabled(True)
        self.search.setFixedWidth(248)
        self.search.setFixedHeight(34)
        self.search.setStyleSheet("QLineEdit { color:#e8e9ed; background:#191b21; border:1px solid #343740; border-radius:9px; padding:0 11px; font-size:11px; } QLineEdit:focus { border-color:#696e79; } QLineEdit::placeholder { color:#767b86; }")
        self.search.textChanged.connect(self._render_tiles)
        library_header.addWidget(self.search)
        content_layout.addLayout(library_header)

        self.category_row_container = QWidget()
        self.category_row_container.setStyleSheet("background:transparent;")
        self.category_row = QHBoxLayout(self.category_row_container)
        self.category_row.setContentsMargins(0, 0, 0, 0)
        self.category_row.setSpacing(7)
        self.category_buttons: dict[str, QPushButton] = {}
        for category, _ in CATEGORIES:
            button = QPushButton(category)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFixedHeight(34)
            button.clicked.connect(lambda checked=False, value=category: self.activate_category(value))
            self.category_buttons[category] = button
            self.category_row.addWidget(button)
        self.category_row.addStretch()
        content_layout.addWidget(self.category_row_container)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("QScrollArea { background:transparent; border:0; } QScrollBar:vertical { background:#17191e; width:8px; margin:2px; border-radius:4px; } QScrollBar::handle:vertical { background:#454953; min-height:22px; border-radius:4px; } QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }")
        self.library = QWidget()
        self.library.setStyleSheet("background:transparent;")
        self.grid = QGridLayout(self.library)
        self.grid.setContentsMargins(1, 1, 5, 8)
        self.grid.setHorizontalSpacing(9)
        self.grid.setVerticalSpacing(9)
        self.scroll.setWidget(self.library)
        self.results_scroll = QScrollArea()
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.results_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.results_scroll.setStyleSheet(self.scroll.styleSheet())
        self.results_library = QWidget()
        self.results_library.setStyleSheet("background:transparent;")
        self.results_layout = QVBoxLayout(self.results_library)
        self.results_layout.setContentsMargins(1, 1, 7, 10)
        self.results_layout.setSpacing(10)
        self.results_scroll.setWidget(self.results_library)
        self.content_stack = QStackedWidget()
        self.content_stack.addWidget(self.scroll)
        self.content_stack.addWidget(self.results_scroll)
        content_layout.addWidget(self.content_stack, 1)

        footer = QHBoxLayout()
        self.connection_label = QLabel("Loading item library…")
        self.connection_label.setStyleSheet("color:#7d828d; font-size:10px;")
        footer.addWidget(self.connection_label)
        footer.addStretch()
        self.footer_source = QLabel("WIKI ICONS  ·  LOCAL BACKUP ENABLED")
        self.footer_source.setStyleSheet("color:#656a74; font-size:8px; font-weight:800; letter-spacing:1px;")
        footer.addWidget(self.footer_source)
        footer.addSpacing(15)
        self.create_button = QPushButton("Create Combo   →")
        self.create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.create_button.setFixedSize(174, 42)
        self.create_button.setStyleSheet("QPushButton { color:#17191e; background:#e5e7eb; border:0; border-radius:11px; font-size:12px; font-weight:800; padding:0 15px; } QPushButton:hover { background:#fff; } QPushButton:disabled { color:#8e929b; background:#2a2d34; }")
        self.create_button.clicked.connect(self.create_combo)
        footer.addWidget(self.create_button)
        content_layout.addLayout(footer)

        self._update_category_buttons()
        self._update_main_mode_buttons()
        self._render_tiles()
        self._validate_loadout()

    def _make_titlebar(self) -> QWidget:
        bar = TitleBar(self._toggle_maximized)
        bar.setFixedHeight(43)
        bar.setStyleSheet("background:#15171c; border-bottom:1px solid #2d3037;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 0, 0, 0)
        layout.setSpacing(8)
        mark = QLabel("B")
        mark.setFixedSize(22, 22)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setStyleSheet("color:#17191e; background:#dfe1e6; border-radius:6px; font-size:14px; font-weight:900;")
        mark.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        name = QLabel("Blox Fruits Combo Creator")
        name.setStyleSheet("color:#d9dbe0; font-size:10px; font-weight:650; background:transparent;")
        name.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.version_label = QLabel(f"v{__version__}")
        self.version_label.setObjectName("versionLabel")
        self.version_label.setStyleSheet(
            "color:#9aa0ab; background:#20232a; border:1px solid #2d3037; border-radius:7px;"
            " padding:1px 7px; font-size:10px; font-weight:650;"
        )
        self.version_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.version_label.setFixedHeight(20)
        layout.addWidget(mark)
        layout.addWidget(name)
        layout.addWidget(self.version_label, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addStretch()
        self.minimize_button = self._window_button("−", "Minimize")
        self.maximize_button = self._window_button("□", "Maximize")
        self.close_button = self._window_button("×", "Close")
        self.minimize_button.clicked.connect(self.showMinimized)
        self.maximize_button.clicked.connect(self._toggle_maximized)
        self.close_button.clicked.connect(self.close)
        layout.addWidget(self.minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(self.close_button)
        return bar

    @staticmethod
    def _window_button(label: str, tooltip: str) -> QPushButton:
        button = QPushButton(label)
        button.setToolTip(tooltip)
        button.setFixedSize(42, 43)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet("QPushButton { color:#aeb2bb; background:transparent; border:0; border-radius:0; font-size:15px; } QPushButton:hover { color:#fff; background:#2b2e35; }")
        return button

    def _install_shortcuts(self) -> None:
        shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        shortcut.activated.connect(self.search.setFocus)
        escape = QShortcut(QKeySequence("Escape"), self)
        escape.activated.connect(self.search.clear)

    def set_catalog(self, items: list[CatalogItem]) -> None:
        self.catalog = {category: [] for category, _ in CATEGORIES}
        for item in items:
            if item.category in self.catalog:
                self.catalog[item.category].append(item)
        for category in self.catalog:
            self.catalog[category].sort(key=lambda item: item.name.casefold())
        if hasattr(self, "grid"):
            self._update_category_buttons()
            self._render_tiles()

    def set_connection_state(self, online: bool, message: str) -> None:
        if online:
            self.refresh_badge.setText("●  WIKI UPDATED")
            self.refresh_badge.setStyleSheet("color:#c5d7c9; background:#1b2620; border:1px solid #35463a; border-radius:10px; padding:8px 11px; font-size:9px; font-weight:800; letter-spacing:.6px;")
        else:
            self.refresh_badge.setText("●  LOCAL MODE")
            self.refresh_badge.setStyleSheet("color:#d4c7a9; background:#28251e; border:1px solid #4a4130; border-radius:10px; padding:8px 11px; font-size:9px; font-weight:800; letter-spacing:.6px;")
        self.connection_label.setText(message)

    def open_data_folder(self) -> None:
        folder = user_data_dir()
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder))):
            self.connection_label.setText(f"Could not open {folder}")

    def activate_category(self, category: str) -> None:
        if category not in self.catalog:
            return
        if self._results_mode:
            self._show_item_library()
        self.active_category = category
        self._update_category_buttons()
        self._render_tiles()
        self._validate_loadout()

    def _update_category_buttons(self) -> None:
        for category, button in getattr(self, "category_buttons", {}).items():
            active = category == self.active_category
            button.setText(f"{category}  ·  {len(self.catalog.get(category, []))}")
            button.setStyleSheet(
                "QPushButton { color:#111318; background:#dedfe3; border:1px solid #dedfe3; border-radius:9px; padding:0 12px; font-size:10px; font-weight:800; } QPushButton:hover { background:#fff; }"
                if active else
                "QPushButton { color:#a8acb5; background:#191b21; border:1px solid #30333b; border-radius:9px; padding:0 12px; font-size:10px; font-weight:700; } QPushButton:hover { color:#f1f2f4; border-color:#555a65; }"
            )

    def _render_tiles(self, *_args) -> None:
        if not hasattr(self, "grid"):
            return
        while self.grid.count():
            child = self.grid.takeAt(0)
            widget = child.widget()
            if widget:
                widget.deleteLater()
        query = self.search.text().strip().casefold() if hasattr(self, "search") else ""
        source = self.catalog.get(self.active_category, [])
        matches = [item for item in source if query in item.name.casefold()]
        self.library_title.setText(f"{self.active_category.upper()} LIBRARY")
        self.item_count.setText(f"{len(matches)} item{'s' if len(matches) != 1 else ''}")
        columns = max(1, min(8, (self.width() - 120) // 154))
        for index, item in enumerate(matches):
            tile = ItemTile(item, self.library)
            tile.clicked.connect(self.select_item)
            self.grid.addWidget(tile, index // columns, index % columns, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        if not matches:
            empty = QLabel("No items match your search.")
            empty.setStyleSheet("color:#777c87; font-size:12px; padding:20px 8px;")
            self.grid.addWidget(empty, 0, 0)
        self.grid.setRowStretch(math.ceil(max(1, len(matches)) / columns), 1)

    def select_item(self, item: CatalogItem) -> None:
        if self._results_mode:
            self._show_item_library()
        slot = self.slots.get(item.category)
        if not slot or not slot.enabled:
            self.connection_label.setText(f"{item.category} is excluded · right-click its slot to re-enable it")
            return
        slot.set_item(item)
        self.activate_category(item.category)
        self.connection_label.setText(f"{item.name} added to your {item.category.lower()} slot")
        self._validate_loadout()

    def assign_dropped_item(self, category: str, payload: dict) -> None:
        if payload.get("category") != category:
            return
        item = next((entry for entry in self.catalog.get(category, []) if entry.name == payload.get("name")), None)
        if item:
            self.select_item(item)

    def _select_main_mode(self, main_mode: str) -> None:
        category = {
            "Fruit Main": "Fruit",
            "Sword Main": "Sword",
            "Gun Main": "Gun",
        }.get(main_mode)
        if not category or category not in self.slots:
            return
        if self._results_mode:
            self._show_item_library()

        self.main_mode = main_mode
        slot = self.slots[category]
        if not slot.enabled:
            slot.set_enabled(True)
            slot.set_item(None)
        style_slot = self.slots["Fighting Style"]
        if not style_slot.enabled:
            style_slot.set_enabled(True)
            style_slot.set_item(None)
        self.active_category = "Fighting Style" if style_slot.item is None else category
        self._update_main_mode_buttons()
        self._update_category_buttons()
        self._render_tiles()
        next_category = self.active_category
        self.connection_label.setText(f"{main_mode} selected · choose an item for the {next_category.lower()} slot")
        self._validate_loadout()

    def _update_main_mode_buttons(self) -> None:
        for mode, button in self.main_mode_buttons.items():
            active = mode == self.main_mode
            button.setChecked(active)
            button.setStyleSheet(
                "QPushButton { color:#17191e; background:#dfe1e6; border:1px solid #e5e7eb; border-radius:8px; padding:0 11px; font-size:9px; font-weight:800; } QPushButton:hover { background:#fff; } QPushButton:disabled { color:#8e929b; background:#2a2d34; border-color:#33363e; }"
                if active else
                "QPushButton { color:#777c87; background:#191b21; border:1px solid #30333b; border-radius:8px; padding:0 11px; font-size:9px; font-weight:700; } QPushButton:hover { color:#c5c8d0; border-color:#50545e; } QPushButton:disabled { color:#555a64; background:#15171b; border-color:#292c33; }"
            )

    def toggle_slot(self, category: str) -> None:
        if self._results_mode:
            self._show_item_library()
        slot = self.slots.get(category)
        if not slot:
            return
        slot.set_enabled(not slot.enabled)
        if not slot.enabled:
            slot.set_item(None)
            main_category = {
                "Fruit Main": "Fruit",
                "Sword Main": "Sword",
                "Gun Main": "Gun",
            }.get(self.main_mode) if self.main_mode else None
            if self.main_mode and (category == "Fighting Style" or main_category == category):
                self.main_mode = None
                self._update_main_mode_buttons()
            self.connection_label.setText(f"{category} excluded · right-click the slot to include it again")
        else:
            self.active_category = category
            self.connection_label.setText(f"{category} is required again · choose an item or drop it into the slot")
        self._update_category_buttons()
        self._validate_loadout()

    def _validate_loadout(self) -> None:
        required = [slot for slot in self.slots.values() if slot.enabled]
        ready = len(required) >= 2 and all(slot.item is not None for slot in required)
        self.create_button.setEnabled(ready)
        for category, slot in self.slots.items():
            slot.set_selected(category == self.active_category)
        if ready:
            mode_hint = f" using {self.main_mode} move-count rules" if self.main_mode else ""
            self.create_button.setToolTip("Search saved wiki combos and generate routes from this loadout" + mode_hint)
        else:
            self.create_button.setToolTip("Select items in at least two active slots")

    def create_combo(self) -> None:
        selected = {
            category: slot.item.name
            for category, slot in self.slots.items()
            if slot.enabled and slot.item is not None
        }
        if len(selected) < 2:
            self.connection_label.setText("Choose at least two items to search for combos")
            return
        if self._combo_worker and self._combo_worker.isRunning():
            return

        self.create_button.setEnabled(False)
        self.create_button.setText("Searching…")
        for button in self.main_mode_buttons.values():
            button.setEnabled(False)
        for slot in self.slots.values():
            slot.setEnabled(False)
        self._show_combo_loading(len(selected), self.main_mode)
        worker = ComboSearchWorker(selected, self.main_mode)
        worker.results_ready.connect(self._show_combo_results)
        worker.finished.connect(self._combo_worker_finished)
        worker.finished.connect(worker.deleteLater)
        self._combo_worker = worker
        QTimer.singleShot(90, worker.start)

    def _combo_worker_finished(self) -> None:
        self._combo_worker = None
        for button in self.main_mode_buttons.values():
            button.setEnabled(True)
        for slot in self.slots.values():
            slot.setEnabled(True)
        self._update_main_mode_buttons()
        self._validate_loadout()

    def _clear_results(self) -> None:
        self._open_result_card = None
        while self.results_layout.count():
            child = self.results_layout.takeAt(0)
            widget = child.widget()
            if widget:
                widget.hide()
                widget.deleteLater()

    def _show_combo_loading(self, selected_count: int, main_mode: str | None = None) -> None:
        self._results_mode = True
        self.library_title.setText("COMBO RESULTS")
        self.item_count.setText("Searching…")
        self.search.hide()
        self.category_row_widget().hide()
        self.back_to_library.show()
        self.content_stack.setCurrentWidget(self.results_scroll)
        self._clear_results()
        self.results_scroll.verticalScrollBar().setValue(0)
        self._result_index_counter = 0

        self.results_layout.addStretch(1)
        panel = QFrame()
        panel.setStyleSheet("QFrame { background:#17191e; border:1px solid #30333b; border-radius:16px; }")
        panel.setMinimumHeight(188)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(22, 24, 22, 23)
        panel_layout.setSpacing(10)
        label = QLabel("Searching for a combo that flows")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color:#eceef2; font-size:16px; font-weight:700; background:transparent; border:0;")
        mode_text = f" with the {main_mode} move-count rules" if main_mode else ""
        detail = QLabel(f"Checking saved wiki combos and building candidates from your {selected_count}-item loadout{mode_text}…")
        detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        detail.setWordWrap(True)
        detail.setStyleSheet("color:#9297a2; font-size:11px; background:transparent; border:0;")
        spinner = QProgressBar()
        spinner.setRange(0, 0)
        spinner.setTextVisible(False)
        spinner.setFixedHeight(6)
        spinner.setStyleSheet("QProgressBar { background:#292c33; border:0; border-radius:3px; } QProgressBar::chunk { background:#c9ccd3; border-radius:3px; }")
        panel_layout.addStretch(1)
        panel_layout.addWidget(label)
        panel_layout.addWidget(detail)
        panel_layout.addSpacing(8)
        panel_layout.addWidget(spinner)
        panel_layout.addStretch(1)
        self.results_layout.addWidget(panel)
        self.results_layout.addStretch(1)

    def _show_item_library(self) -> None:
        if not hasattr(self, "content_stack"):
            return
        self._results_mode = False
        self.back_to_library.hide()
        self.search.show()
        self.category_row_widget().show()
        self.content_stack.setCurrentWidget(self.scroll)
        self._update_category_buttons()
        self._render_tiles()

    def category_row_widget(self) -> QWidget:
        return self.category_row_container

    def _show_combo_results(self, results: object, error: str) -> None:
        self.create_button.setText("Create Combo   →")
        self._results_mode = True
        self.library_title.setText("COMBO RESULTS")
        self.search.hide()
        self.category_row_widget().hide()
        self.back_to_library.show()
        self.content_stack.setCurrentWidget(self.results_scroll)
        self._clear_results()
        self.results_scroll.verticalScrollBar().setValue(0)
        self._result_index_counter = 0

        if error:
            self.item_count.setText("Search could not finish")
            self.connection_label.setText("Combo search stopped · " + error)
            self._add_result_message("Combo search could not finish", error)
            return

        result_data = results if isinstance(results, dict) else {}
        wiki = result_data.get("wiki", [])
        generated = result_data.get("generated", [])
        similar = result_data.get("similar", [])
        main_mode = result_data.get("main_mode")
        total = len(wiki) + len(generated) + len(similar)
        self.item_count.setText(f"{total} suggestion{'s' if total != 1 else ''}")
        self.connection_label.setText(
            f"Found {len(wiki)} matching wiki combos · {len(generated)} generated candidates · {len(similar)} similar references"
        )
        catalog_items = {
            (item.category, re.sub(r"[^a-z0-9]+", "_", item.name.casefold()).strip("_")): item
            for entries in self.catalog.values() for item in entries
        }

        if generated:
            profile_text = {
                "Fruit Main": "Fruit Main: 2–4 fruit moves, at least 2 fighting-style moves, preferably 1–2 sword moves and about 1 gun move.",
                "Sword Main": "Sword Main: both sword moves and at least 2 fighting-style moves; 3 fighting-style moves are preferred.",
                "Gun Main": "Gun Main: both gun moves and at least 2 fighting-style moves; 3 fighting-style moves are preferred.",
            }.get(main_mode, "")
            self._add_result_section(
                "ENGINE PICKS",
                "Sorted by item switches (Easy 0–2, Medium 3–5, Hard 6+), then move count (longest first); only 6+ move routes are shown. " + profile_text,
                generated,
                catalog_items,
            )
        if wiki:
            self._add_result_section(
                "WIKI MATCHES",
                "Published combos using your selected items. Wiki suggestions are capped at 8 overall: 3 easy, 3 medium, and 2 hard or harder.",
                wiki,
                catalog_items,
            )
        if similar:
            self._add_result_section(
                "SIMILAR WIKI COMBOS",
                "These use your selected fruit and fighting style, with a different sword or gun; they share the same 8-suggestion limit.",
                similar,
                catalog_items,
            )
        if not total:
            self._add_result_message(
                "No combo routes found for this loadout",
                "Try a different item combination. Generated routes currently need a characterized Ken-breaking opener and extender path; wiki examples are shown only when at least two equipped items match.",
            )
        self.results_layout.addStretch(1)

    def _add_result_section(
        self,
        title: str,
        subtitle: str,
        suggestions: list[ComboSuggestion],
        catalog_items: dict[tuple[str, str], CatalogItem],
    ) -> None:
        header = QWidget()
        header.setStyleSheet("background:transparent;")
        layout = QVBoxLayout(header)
        layout.setContentsMargins(1, 10, 1, 2)
        layout.setSpacing(3)
        heading = QLabel(title)
        heading.setStyleSheet("color:#d9dce2; font-size:10px; font-weight:850; letter-spacing:1.4px; background:transparent;")
        caption = QLabel(f"{len(suggestions)} result{'s' if len(suggestions) != 1 else ''}  ·  {subtitle}")
        caption.setWordWrap(True)
        caption.setStyleSheet("color:#7e838e; font-size:9px; background:transparent;")
        layout.addWidget(heading)
        layout.addWidget(caption)
        self.results_layout.addWidget(header)
        for suggestion in suggestions:
            self._result_index_counter += 1
            card = ComboResultCard(suggestion, catalog_items, self._result_index_counter, self.results_library)
            card.expanded_changed.connect(self._toggle_result_card)
            self.results_layout.addWidget(card)

    def _add_result_message(self, title: str, detail: str) -> None:
        message = QFrame()
        message.setStyleSheet("QFrame { background:#17191e; border:1px solid #30333b; border-radius:13px; }")
        layout = QVBoxLayout(message)
        layout.setContentsMargins(18, 17, 18, 17)
        heading = QLabel(title)
        heading.setStyleSheet("color:#e8e9ed; font-size:13px; font-weight:700; background:transparent; border:0;")
        body = QLabel(detail)
        body.setWordWrap(True)
        body.setStyleSheet("color:#9499a4; font-size:10px; background:transparent; border:0;")
        layout.addWidget(heading)
        layout.addWidget(body)
        self.results_layout.addWidget(message)

    def _toggle_result_card(self, card: ComboResultCard, expanded: bool) -> None:
        if expanded:
            previous = self._open_result_card
            if previous is not None and previous is not card:
                previous.set_expanded(False)
            self._open_result_card = card
        elif self._open_result_card is card:
            self._open_result_card = None

    def _toggle_maximized(self) -> None:
        if self.isMaximized():
            self.showNormal()
            self.maximize_button.setText("□")
        else:
            self.showMaximized()
            self.maximize_button.setText("❐")

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and not self.isMaximized():
            edges = self._edge_at(event.position().toPoint())
            if edges and self.windowHandle():
                self.windowHandle().startSystemResize(edges)
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.isMaximized():
            return
        edges = self._edge_at(event.position().toPoint())
        cursors = {
            Qt.Edge.LeftEdge | Qt.Edge.TopEdge: Qt.CursorShape.SizeFDiagCursor,
            Qt.Edge.RightEdge | Qt.Edge.BottomEdge: Qt.CursorShape.SizeFDiagCursor,
            Qt.Edge.RightEdge | Qt.Edge.TopEdge: Qt.CursorShape.SizeBDiagCursor,
            Qt.Edge.LeftEdge | Qt.Edge.BottomEdge: Qt.CursorShape.SizeBDiagCursor,
            Qt.Edge.LeftEdge: Qt.CursorShape.SizeHorCursor,
            Qt.Edge.RightEdge: Qt.CursorShape.SizeHorCursor,
            Qt.Edge.TopEdge: Qt.CursorShape.SizeVerCursor,
            Qt.Edge.BottomEdge: Qt.CursorShape.SizeVerCursor,
        }
        self.setCursor(cursors.get(edges, Qt.CursorShape.ArrowCursor))

    def _edge_at(self, pos: QPoint):
        if pos.x() < self.RESIZE_MARGIN:
            horizontal = Qt.Edge.LeftEdge
        elif pos.x() >= self.width() - self.RESIZE_MARGIN:
            horizontal = Qt.Edge.RightEdge
        else:
            horizontal = None
        if pos.y() < self.RESIZE_MARGIN:
            vertical = Qt.Edge.TopEdge
        elif pos.y() >= self.height() - self.RESIZE_MARGIN:
            vertical = Qt.Edge.BottomEdge
        else:
            vertical = None
        if horizontal and vertical:
            return horizontal | vertical
        return horizontal or vertical

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "grid"):
            self._render_tiles()


class TitleBar(QWidget):
    """Frameless title strip with native Windows drag and double-click behavior."""

    def __init__(self, maximize_callback, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._maximize_callback = maximize_callback

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self.window().windowHandle()
            if handle:
                handle.startSystemMove()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._maximize_callback()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)
