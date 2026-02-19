"""
gui.py — Modern PyQt6 GUI for PassVault password manager.
"""

import time
import datetime

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QFormLayout, QCheckBox, QSlider, QMessageBox,
    QStackedWidget, QFrame, QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect,
    QAbstractItemView,
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QFont, QIcon, QColor, QClipboard

from vault import save_vault, load_vault, vault_exists, new_entry
from generator import generate_password

# ─── Global Stylesheet ───────────────────────────────────────────────────────

STYLESHEET = """
/* ── Base ─────────────────────────────────────────────────── */
QMainWindow, QDialog {
    background-color: #0f0f1a;
}
QWidget {
    color: #e2e4f6;
    font-family: 'Segoe UI', 'Roboto', sans-serif;
    font-size: 13px;
}

/* ── Cards ────────────────────────────────────────────────── */
QFrame#card {
    background-color: #1a1b2e;
    border: 1px solid #2a2c4a;
    border-radius: 16px;
}
QFrame#topbar {
    background-color: #1a1b2e;
    border-bottom: 1px solid #2a2c4a;
    border-radius: 0px;
}
QFrame#statusbar {
    background-color: #1a1b2e;
    border-top: 1px solid #2a2c4a;
    border-radius: 0px;
}

/* ── Inputs ───────────────────────────────────────────────── */
QLineEdit {
    background-color: #232440;
    border: 1px solid #3d3f6e;
    border-radius: 10px;
    padding: 10px 14px;
    color: #e2e4f6;
    font-size: 14px;
    selection-background-color: #7c6ff7;
}
QLineEdit:focus {
    border: 1.5px solid #7c6ff7;
}
QLineEdit#search {
    background-color: #232440;
    border-radius: 10px;
    padding: 8px 14px;
    min-width: 260px;
}

/* ── Buttons ──────────────────────────────────────────────── */
QPushButton#accent {
    background-color: #7c6ff7;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton#accent:hover {
    background-color: #9589ff;
}
QPushButton#accent:pressed {
    background-color: #6358d4;
}
QPushButton#danger {
    background-color: #f7576c;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton#danger:hover {
    background-color: #ff7888;
}
QPushButton#ghost {
    background-color: transparent;
    color: #7c6ff7;
    border: 1px solid #3d3f6e;
    border-radius: 10px;
    padding: 10px 24px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton#ghost:hover {
    background-color: #232440;
    border-color: #7c6ff7;
}
QPushButton#icon {
    background-color: transparent;
    color: #8b8db0;
    border: 1px solid #3d3f6e;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 14px;
}
QPushButton#icon:hover {
    background-color: #232440;
    color: #e2e4f6;
    border-color: #7c6ff7;
}

/* ── Table ────────────────────────────────────────────────── */
QTableWidget {
    background-color: #1a1b2e;
    border: 1px solid #2a2c4a;
    border-radius: 12px;
    gridline-color: #2a2c4a;
    selection-background-color: #7c6ff7;
    selection-color: #ffffff;
    outline: none;
}
QTableWidget::item {
    padding: 8px 12px;
    border-bottom: 1px solid #22223a;
}
QTableWidget::item:hover {
    background-color: #232440;
}
QHeaderView::section {
    background-color: #13132a;
    color: #7c6ff7;
    font-weight: bold;
    font-size: 12px;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #2a2c4a;
}

/* ── Checkbox ─────────────────────────────────────────────── */
QCheckBox {
    spacing: 8px;
    color: #e2e4f6;
    font-size: 13px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #3d3f6e;
    background-color: #232440;
}
QCheckBox::indicator:checked {
    background-color: #7c6ff7;
    border-color: #7c6ff7;
}

/* ── Slider ───────────────────────────────────────────────── */
QSlider::groove:horizontal {
    background: #232440;
    border-radius: 4px;
    height: 8px;
}
QSlider::handle:horizontal {
    background: #7c6ff7;
    border-radius: 8px;
    width: 16px;
    height: 16px;
    margin: -4px 0;
}
QSlider::sub-page:horizontal {
    background: #7c6ff7;
    border-radius: 4px;
}

/* ── Scrollbar ────────────────────────────────────────────── */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #3d3f6e;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #7c6ff7;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


# ─── Main Window ──────────────────────────────────────────────────────────────

class PasswordManagerApp(QMainWindow):
    CLIPBOARD_CLEAR_MS = 15_000

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔐 PassVault — Password Manager")
        self.setMinimumSize(960, 640)
        self.resize(1080, 720)
        self.setStyleSheet(STYLESHEET)

        # State
        self.master_password = ""
        self.entries: list[dict] = []
        self._clip_timer = QTimer(self)
        self._clip_timer.setSingleShot(True)
        self._clip_timer.timeout.connect(self._clear_clipboard)

        # Stacked widget for screen transitions
        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        self._build_login_screen()
        self._build_vault_screen()
        self._stack.setCurrentIndex(0)

    # ═══════════════════════════════════════════════════════════════════════
    #  LOGIN SCREEN
    # ═══════════════════════════════════════════════════════════════════════

    def _build_login_screen(self):
        page = QWidget()
        page.setStyleSheet("background-color: #0f0f1a;")
        outer = QVBoxLayout(page)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("card")
        card.setFixedSize(420, 480)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 36, 40, 36)
        card_layout.setSpacing(6)

        # Glow effect
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(60)
        glow.setColor(QColor("#7c6ff7"))
        glow.setOffset(0, 0)
        card.setGraphicsEffect(glow)

        # Icon
        icon_lbl = QLabel("🔐")
        icon_lbl.setFont(QFont("Segoe UI Emoji", 44))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(icon_lbl)

        # Title
        self._login_title = QLabel()
        self._login_title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        self._login_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self._login_title)

        subtitle = QLabel()
        subtitle.setStyleSheet("color: #8b8db0; font-size: 12px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._login_subtitle = subtitle
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(18)

        # Password field
        self._login_pw = QLineEdit()
        self._login_pw.setEchoMode(QLineEdit.EchoMode.Password)
        self._login_pw.setPlaceholderText("Master password")
        self._login_pw.returnPressed.connect(self._on_login_submit)
        card_layout.addWidget(self._login_pw)

        # Show password
        show_cb = QCheckBox("Show password")
        show_cb.setStyleSheet("color: #8b8db0; font-size: 11px;")
        show_cb.toggled.connect(lambda c: self._login_pw.setEchoMode(
            QLineEdit.EchoMode.Normal if c else QLineEdit.EchoMode.Password))
        card_layout.addWidget(show_cb)

        # Confirm field (for new vault)
        self._confirm_label = QLabel("Confirm password")
        self._confirm_label.setStyleSheet("color: #8b8db0; font-size: 11px; margin-top: 8px;")
        card_layout.addWidget(self._confirm_label)
        self._login_confirm = QLineEdit()
        self._login_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self._login_confirm.setPlaceholderText("Re-enter password")
        self._login_confirm.returnPressed.connect(self._on_login_submit)
        card_layout.addWidget(self._login_confirm)

        # Error label
        self._login_err = QLabel("")
        self._login_err.setStyleSheet("color: #f7576c; font-size: 11px;")
        self._login_err.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(self._login_err)
        card_layout.addSpacing(10)

        # Submit button
        self._login_btn = QPushButton()
        self._login_btn.setObjectName("accent")
        self._login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._login_btn.clicked.connect(self._on_login_submit)
        card_layout.addWidget(self._login_btn)

        card_layout.addStretch()
        outer.addWidget(card)
        self._login_page = page
        self._stack.addWidget(page)

    def _prepare_login(self):
        """Reset the login screen for the current vault state."""
        is_new = not vault_exists()
        self._login_title.setText("Create Your Vault" if is_new else "Unlock Vault")
        self._login_subtitle.setText(
            "Choose a strong master password" if is_new else "Enter your master password")
        self._login_btn.setText("🔐  Create Vault" if is_new else "🔓  Unlock")
        self._confirm_label.setVisible(is_new)
        self._login_confirm.setVisible(is_new)
        self._login_pw.clear()
        self._login_confirm.clear()
        self._login_err.clear()
        self._login_pw.setFocus()

    def _on_login_submit(self):
        is_new = not vault_exists()
        pwd = self._login_pw.text()
        if not pwd:
            self._login_err.setText("Password cannot be empty")
            return
        if is_new:
            if pwd != self._login_confirm.text():
                self._login_err.setText("Passwords do not match")
                return
            if len(pwd) < 8:
                self._login_err.setText("Must be at least 8 characters")
                return
            self.master_password = pwd
            self.entries = []
            save_vault(self.entries, self.master_password)
            self._switch_to_vault()
        else:
            try:
                self.entries = load_vault(pwd)
                self.master_password = pwd
                self._switch_to_vault()
            except Exception:
                self._login_err.setText("❌ Incorrect master password")

    # ═══════════════════════════════════════════════════════════════════════
    #  VAULT SCREEN
    # ═══════════════════════════════════════════════════════════════════════

    def _build_vault_screen(self):
        page = QWidget()
        page.setStyleSheet("background-color: #0f0f1a;")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Top bar ───────────────────────────────────────────────────────
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(60)
        tb_layout = QHBoxLayout(topbar)
        tb_layout.setContentsMargins(24, 0, 24, 0)

        logo = QLabel("🔐  PassVault")
        logo.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        logo.setStyleSheet("color: #7c6ff7;")
        tb_layout.addWidget(logo)
        tb_layout.addStretch()

        lock_btn = QPushButton("🔒  Lock")
        lock_btn.setObjectName("ghost")
        lock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lock_btn.clicked.connect(self._lock_vault)
        tb_layout.addWidget(lock_btn)
        layout.addWidget(topbar)

        # ── Toolbar ───────────────────────────────────────────────────────
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #0f0f1a;")
        tl = QHBoxLayout(toolbar)
        tl.setContentsMargins(24, 14, 24, 8)

        self._search = QLineEdit()
        self._search.setObjectName("search")
        self._search.setPlaceholderText("🔍  Search entries…")
        self._search.textChanged.connect(self._refresh_table)
        tl.addWidget(self._search)
        tl.addStretch()

        for text, name, handler in [
            ("📋  Copy", "ghost", self._copy_password),
            ("＋  Add Entry", "accent", self._add_entry),
            ("✏️  Edit", "ghost", self._edit_selected),
            ("🗑  Delete", "danger", self._delete_selected),
        ]:
            btn = QPushButton(text)
            btn.setObjectName(name)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(handler)
            tl.addWidget(btn)

        layout.addWidget(toolbar)

        # ── Table ─────────────────────────────────────────────────────────
        self._table = QTableWidget()
        self._table.setColumnCount(5)
        self._table.setHorizontalHeaderLabels(["Site / App", "Username", "Password", "Notes", "Modified"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self._table.verticalHeader().setVisible(False)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setShowGrid(False)
        self._table.verticalHeader().setDefaultSectionSize(44)
        self._table.doubleClicked.connect(self._edit_selected)

        table_wrapper = QWidget()
        table_wrapper.setStyleSheet("background-color: #0f0f1a;")
        tw_layout = QVBoxLayout(table_wrapper)
        tw_layout.setContentsMargins(24, 4, 24, 16)
        tw_layout.addWidget(self._table)
        layout.addWidget(table_wrapper, 1)

        # ── Status bar ────────────────────────────────────────────────────
        status = QFrame()
        status.setObjectName("statusbar")
        status.setFixedHeight(36)
        sl = QHBoxLayout(status)
        sl.setContentsMargins(24, 0, 24, 0)
        self._status_label = QLabel("")
        self._status_label.setStyleSheet("color: #8b8db0; font-size: 11px;")
        sl.addWidget(self._status_label)
        layout.addWidget(status)

        self._vault_page = page
        self._stack.addWidget(page)

    # ── Screen transitions ────────────────────────────────────────────────

    def _switch_to_vault(self):
        self._refresh_table()
        self._stack.setCurrentIndex(1)

    def _lock_vault(self):
        self.master_password = ""
        self.entries = []
        self._prepare_login()
        self._stack.setCurrentIndex(0)

    # ── Table helpers ─────────────────────────────────────────────────────

    def _refresh_table(self):
        query = self._search.text().lower()
        self._table.setRowCount(0)

        for entry in self.entries:
            if query and query not in entry["site"].lower() and query not in entry["username"].lower():
                continue
            row = self._table.rowCount()
            self._table.insertRow(row)

            self._table.setItem(row, 0, QTableWidgetItem(entry["site"]))
            self._table.setItem(row, 1, QTableWidgetItem(entry["username"]))
            self._table.setItem(row, 2, QTableWidgetItem("●" * min(len(entry["password"]), 14)))
            self._table.setItem(row, 3, QTableWidgetItem(entry.get("notes", "")))
            mod = datetime.datetime.fromtimestamp(entry["modified"]).strftime("%Y-%m-%d %H:%M")
            self._table.setItem(row, 4, QTableWidgetItem(mod))

            # Store entry id in the first column's data
            self._table.item(row, 0).setData(Qt.ItemDataRole.UserRole, entry["id"])

        self._status_label.setText(f"{self._table.rowCount()} entries")

    def _get_selected_entry(self) -> dict | None:
        rows = self._table.selectionModel().selectedRows()
        if not rows:
            QMessageBox.warning(self, "No selection", "Please select an entry first.")
            return None
        eid = self._table.item(rows[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        for e in self.entries:
            if e["id"] == eid:
                return e
        return None

    # ── CRUD ──────────────────────────────────────────────────────────────

    def _add_entry(self):
        dlg = EntryDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            self.entries.append(new_entry(data["site"], data["username"], data["password"], data["notes"]))
            self._save_and_refresh()

    def _edit_selected(self):
        entry = self._get_selected_entry()
        if not entry:
            return
        dlg = EntryDialog(self, entry)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            entry["site"] = data["site"]
            entry["username"] = data["username"]
            entry["password"] = data["password"]
            entry["notes"] = data["notes"]
            entry["modified"] = time.time()
            self._save_and_refresh()

    def _delete_selected(self):
        entry = self._get_selected_entry()
        if not entry:
            return
        reply = QMessageBox.question(self, "Delete entry",
                                      f'Delete "{entry["site"]}"?',
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.entries = [e for e in self.entries if e["id"] != entry["id"]]
            self._save_and_refresh()

    def _copy_password(self):
        entry = self._get_selected_entry()
        if not entry:
            return
        clipboard = QApplication.clipboard()
        clipboard.setText(entry["password"])
        self._status_label.setText("✅ Password copied — auto-clears in 15 s")
        self._clip_timer.start(self.CLIPBOARD_CLEAR_MS)

    def _clear_clipboard(self):
        clipboard = QApplication.clipboard()
        clipboard.clear()
        self._status_label.setText("🔒 Clipboard cleared")

    def _save_and_refresh(self):
        save_vault(self.entries, self.master_password)
        self._refresh_table()

    def showEvent(self, event):
        super().showEvent(event)
        self._prepare_login()


# ─── Entry Dialog ─────────────────────────────────────────────────────────────

class EntryDialog(QDialog):
    def __init__(self, parent, entry: dict | None = None):
        super().__init__(parent)
        self.setWindowTitle("Edit Entry" if entry else "New Entry")
        self.setFixedSize(480, 440)
        self.setStyleSheet(parent.styleSheet())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(8)

        title = QLabel("✏️  Edit Entry" if entry else "＋  New Entry")
        title.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #2a2c4a;")
        layout.addWidget(sep)
        layout.addSpacing(8)

        # Fields
        self._fields: dict[str, QLineEdit] = {}
        for label_text, key in [("Site / App", "site"), ("Username", "username"),
                                 ("Password", "password"), ("Notes", "notes")]:
            lbl = QLabel(label_text)
            lbl.setStyleSheet("color: #8b8db0; font-size: 11px;")
            layout.addWidget(lbl)

            row = QHBoxLayout()
            le = QLineEdit()
            le.setPlaceholderText(label_text)
            if entry:
                le.setText(entry.get(key, ""))
            if key == "password":
                le.setEchoMode(QLineEdit.EchoMode.Password)
            self._fields[key] = le
            row.addWidget(le)

            if key == "password":
                show_btn = QPushButton("👁")
                show_btn.setObjectName("icon")
                show_btn.setFixedWidth(38)
                show_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                pw_field = le
                show_btn.clicked.connect(lambda _, f=pw_field: f.setEchoMode(
                    QLineEdit.EchoMode.Normal if f.echoMode() == QLineEdit.EchoMode.Password
                    else QLineEdit.EchoMode.Password))
                row.addWidget(show_btn)

                gen_btn = QPushButton("⚡")
                gen_btn.setObjectName("icon")
                gen_btn.setFixedWidth(38)
                gen_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                gen_btn.clicked.connect(lambda: self._open_generator())
                row.addWidget(gen_btn)

            layout.addLayout(row)

        layout.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ghost")
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("💾  Save")
        save_btn.setObjectName("accent")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _on_save(self):
        if not self._fields["site"].text().strip():
            QMessageBox.warning(self, "Validation", "Site / App cannot be empty.")
            return
        if not self._fields["password"].text():
            QMessageBox.warning(self, "Validation", "Password cannot be empty.")
            return
        self.accept()

    def get_data(self) -> dict:
        return {k: le.text().strip() for k, le in self._fields.items()}

    def _open_generator(self):
        dlg = GeneratorDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._fields["password"].setText(dlg.generated_password)
            self._fields["password"].setEchoMode(QLineEdit.EchoMode.Normal)


# ─── Generator Dialog ────────────────────────────────────────────────────────

class GeneratorDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Password Generator")
        self.setFixedSize(440, 400)
        self.setStyleSheet(parent.styleSheet())
        self.generated_password = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(8)

        title = QLabel("⚡  Password Generator")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #2a2c4a;")
        layout.addWidget(sep)
        layout.addSpacing(8)

        # Preview
        self._preview = QLabel("")
        self._preview.setFont(QFont("Consolas", 13))
        self._preview.setStyleSheet(
            "background-color: #232440; color: #4ade80; padding: 12px; border-radius: 8px;")
        self._preview.setWordWrap(True)
        self._preview.setMinimumHeight(46)
        layout.addWidget(self._preview)
        layout.addSpacing(6)

        # Length
        len_row = QHBoxLayout()
        len_row.addWidget(QLabel("Length"))
        self._len_label = QLabel("20")
        self._len_label.setStyleSheet("color: #7c6ff7; font-weight: bold;")
        len_row.addStretch()
        len_row.addWidget(self._len_label)
        layout.addLayout(len_row)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(8, 64)
        self._slider.setValue(20)
        self._slider.valueChanged.connect(lambda v: (self._len_label.setText(str(v)), self._generate()))
        layout.addWidget(self._slider)
        layout.addSpacing(4)

        # Toggles
        toggle_row = QHBoxLayout()
        self._cb_upper = QCheckBox("ABC")
        self._cb_lower = QCheckBox("abc")
        self._cb_digits = QCheckBox("123")
        self._cb_symbols = QCheckBox("!@#")
        for cb in (self._cb_upper, self._cb_lower, self._cb_digits, self._cb_symbols):
            cb.setChecked(True)
            cb.toggled.connect(self._generate)
            toggle_row.addWidget(cb)
        toggle_row.addStretch()
        layout.addLayout(toggle_row)
        layout.addSpacing(8)

        # Regenerate
        regen = QPushButton("🔄  Regenerate")
        regen.setObjectName("ghost")
        regen.setCursor(Qt.CursorShape.PointingHandCursor)
        regen.clicked.connect(self._generate)
        layout.addWidget(regen)

        layout.addStretch()

        # Use
        use_btn = QPushButton("✅  Use This Password")
        use_btn.setObjectName("accent")
        use_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        use_btn.clicked.connect(self._use)
        layout.addWidget(use_btn)

        self._generate()

    def _generate(self):
        try:
            pw = generate_password(
                length=self._slider.value(),
                use_uppercase=self._cb_upper.isChecked(),
                use_lowercase=self._cb_lower.isChecked(),
                use_digits=self._cb_digits.isChecked(),
                use_symbols=self._cb_symbols.isChecked(),
            )
            self.generated_password = pw
            self._preview.setText(pw)
        except ValueError as exc:
            self._preview.setText(str(exc))

    def _use(self):
        if self.generated_password:
            self.accept()
