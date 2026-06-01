import os
import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from db import run_query
from product import PRODUCT_SQL, price_html, card_style, get_product_pixmap, ProductManager


class AppWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.role = self.user['role_name']
        self.sort_asc = True
        self.resize(900, 600)
        self.setWindowTitle(f"Магазин обуви — Панель: {self.role.upper()}")

        if os.path.exists("logo.png"):
            self.setWindowIcon(QIcon("logo.png"))

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.menu_tab = QWidget()
        self.tabs.addTab(self.menu_tab, 'Меню товаров')
        self.setup_menu()

    def logout(self):
        os.execl(sys.executable, sys.executable, *sys.argv)

    def add_btn(self, text, func, layout):
        btn = QPushButton(text)
        btn.clicked.connect(func)
        layout.addWidget(btn)
        return btn

    def setup_menu(self):
        layout = QVBoxLayout(self.menu_tab)

        exit_btn = self.menuBar().addAction("Выйти")
        exit_btn.triggered.connect(self.logout)

        if self.role == 'admin':
            toolbar = self.addToolBar("Управление")
            toolbar.setMovable(False)

            for label, func in [
                ('Добавить товар', lambda: ProductManager.add_product(self)),
                ('Удалить товар', lambda: ProductManager.delete_product(self)),
                ('Изменить цену/остаток', lambda: ProductManager.change_product(self)),
            ]:
                act = toolbar.addAction(label)
                act.triggered.connect(func)
                toolbar.addSeparator()

        if self.role in ['admin', 'manager']:
            orders_layout = QHBoxLayout()
            orders_layout.addStretch()
            self.add_btn('📋 Управление заказами', self.manage_orders, orders_layout)
            layout.addLayout(orders_layout)

        self.search = None
        self.supplier_cb = None
        self.sort_btn = None
        if self.role != 'client':
            filt = QHBoxLayout()
            self.sort_btn = QPushButton("Склад: По возрастанию")
            self.sort_btn.clicked.connect(self.toggle_sort)

            self.supplier_cb = QComboBox()
            self.supplier_cb.addItem('Все поставщики', None)

            for s in run_query("SELECT supplier_id, name FROM Suppliers", fetch='all') or []:
                self.supplier_cb.addItem(s['name'], s['supplier_id'])

            self.supplier_cb.currentIndexChanged.connect(self.load_product)

            self.search = QLineEdit()
            self.search.setPlaceholderText("Поиск по названию, категории, бренду...")
            self.search.textChanged.connect(self.load_product)

            filt.addWidget(self.sort_btn)
            filt.addWidget(QLabel('Поставщик:'))
            filt.addWidget(self.supplier_cb)
            filt.addStretch()
            filt.addWidget(QLabel('🔍'))
            filt.addWidget(self.search)
            layout.addLayout(filt)

        scroll = QScrollArea(widgetResizable=True)
        self.grid_w = QWidget()
        self.grid = QGridLayout(self.grid_w)
        scroll.setWidget(self.grid_w)
        layout.addWidget(scroll)
        self.load_product()

    def toggle_sort(self):
        if not self.sort_btn:
            return
        self.sort_asc = not self.sort_asc
        self.sort_btn.setText(f"Склад: {'По возрастанию' if self.sort_asc else 'По убыванию'}")
        self.load_product()

    def load_product(self):
        for i in reversed(range(self.grid.count())):
            self.grid.itemAt(i).widget().setParent(None)

        products = run_query(PRODUCT_SQL, fetch='all') or []
        search = self.search.text().strip().lower() if self.search else ''
        sup_id = self.supplier_cb.currentData() if self.supplier_cb else None

        filtered = []
        for p in products:
            if sup_id and p.get('supplier_id') != sup_id:
                continue
            if search:
                text = ' '.join(str(p.get(k) or '') for k in (
                    'name', 'category', 'manufacture'
                )).lower()
                if search not in text:
                    continue
            filtered.append(p)

        if self.role != 'client':
            filtered.sort(key=lambda x: int(x.get('quantity') or 0), reverse=not self.sort_asc)

        for i, p in enumerate(filtered):
            card = QFrame()
            card.setStyleSheet(card_style(p['quantity'], p['discount']))
            card.setFixedHeight(120)
            h = QHBoxLayout(card)

            img_lbl = QLabel()
            img_lbl.setPixmap(get_product_pixmap(p.get('image_path')))
            img_lbl.setFixedSize(80, 80)

            info = QLabel(
                f"<span style='font-size:14px;'><b>{p['name']}</b></span><br>"
                f"Категория: {p.get('category') or '-'} | Бренд: {p.get('manufacture') or '-'}<br>"
                f"Наличие: <b>{p['quantity']} {p['unit']}</b><br>"
                f"Цена: {price_html(p['price'], p['discount'])}"
            )

            discount_box = QLabel(f"Скидка\n{float(p.get('discount') or 0):.0f}%")
            discount_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            discount_box.setFixedSize(80, 50)
            discount_box.setStyleSheet(
                "background-color: #FFF3CD; border: 1px solid #FFC107; "
                "border-radius: 6px; font-weight: bold; color: #6D4C00;"
            )

            h.addWidget(img_lbl)
            h.addWidget(info)
            h.addStretch()
            h.addWidget(discount_box)
            self.grid.addWidget(card, i, 0)

    def manage_orders(self):
        d = QDialog(self)
        d.setWindowTitle("Управление заказами")
        d.resize(700, 450)

        lay = QVBoxLayout(d)

        db_statuses = run_query("SELECT status_id, name FROM Status", fetch='all') or []
        status_map = {s['name']: s['status_id'] for s in db_statuses}

        filter_options = ["Все"] + [s['name'] for s in db_statuses]
        cb = QComboBox()
        cb.addItems(filter_options)

        top = QHBoxLayout()
        top.addWidget(QLabel("<b>Фильтр по статусу заказа:</b>"))
        top.addWidget(cb)
        if self.role == 'admin':
            add_order_btn = QPushButton("Добавить заказ")
            top.addWidget(add_order_btn)
        lay.addLayout(top)
        lst = QListWidget()
        lay.addWidget(lst)

        def load():
            lst.clear()
            sql = """
                  SELECT o.order_id, \
                         o.status_id, \
                         o.address, \
                         o.order_date,
                         u.last_name, \
                         u.first_name, \
                         s.name as status_name
                  FROM Orders o
                           LEFT JOIN Users u ON o.user_id = u.user_id
                           INNER JOIN Status s ON o.status_id = s.status_id
                  ORDER BY o.order_id DESC \
                  """
            for r in run_query(sql, fetch='all') or []:
                if cb.currentText() != "Все" and r['status_name'] != cb.currentText():
                    continue

                buyer = f"{r.get('last_name') or ''} {r.get('first_name') or ''}".strip() or "Гость"
                item_text = f"Заказ #{r['order_id']} от {str(r['order_date'])} | Клиент: {buyer} | Статус: [{r['status_name']}]"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, r)
                lst.addItem(item)

        def change(item):
            if self.role != 'admin':
                QMessageBox.warning(d, "Отказ", "Изменять статус заказов может только Администратор!")
                return

            order_data = item.data(Qt.ItemDataRole.UserRole)
            current_status_name = order_data['status_name']
            statuses_list = [s['name'] for s in db_statuses]

            try:
                current_idx = statuses_list.index(current_status_name)
            except ValueError:
                current_idx = 0

            res, ok = QInputDialog.getItem(d, "Изменение статуса",
                                           f"Новый статус для заказа #{order_data['order_id']}:", statuses_list,
                                           current_idx, False)
            if ok and res:
                run_query(
                    "UPDATE Orders SET status_id=%s WHERE order_id=%s",
                    (status_map[res], order_data['order_id']),
                )
                QMessageBox.information(d, "Успешно", "Статус заказа обновлен")
                load()

        def add_order():
            if self.role != 'admin':
                QMessageBox.warning(d, "Отказ", "Добавлять заказы может только Администратор!")
                return

            clients = run_query(
                """
                SELECT u.user_id, u.username, u.last_name, u.first_name
                FROM Users u
                         INNER JOIN Roles r ON r.role_id = u.role_id
                WHERE r.role_name = 'client'
                ORDER BY u.last_name, u.first_name, u.username
                """,
                fetch='all',
            ) or []
            products = run_query(
                "SELECT product_id, name, quantity FROM Products WHERE quantity > 0 ORDER BY name",
                fetch='all',
            ) or []

            if not clients:
                QMessageBox.warning(d, "Ошибка", "Нет клиентов для оформления заказа")
                return
            if not products:
                QMessageBox.warning(d, "Ошибка", "Нет товаров в наличии")
                return
            if not db_statuses:
                QMessageBox.warning(d, "Ошибка", "Нет статусов заказа")
                return

            client_items = {}
            for client in clients:
                full_name = f"{client.get('last_name') or ''} {client.get('first_name') or ''}".strip()
                label = f"{full_name or client['username']} (ID {client['user_id']})"
                client_items[label] = client

            product_items = {}
            for product in products:
                label = f"{product['name']} - остаток {product['quantity']} шт. (ID {product['product_id']})"
                product_items[label] = product

            client_label, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Клиент:", list(client_items.keys()), 0, False
            )
            if not ok or not client_label:
                return

            product_label, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Товар:", list(product_items.keys()), 0, False
            )
            if not ok or not product_label:
                return

            product = product_items[product_label]
            qty, ok = QInputDialog.getInt(
                d, "Добавить заказ", "Количество:", 1, 1, int(product['quantity'])
            )
            if not ok:
                return

            address, ok = QInputDialog.getText(d, "Добавить заказ", "Адрес доставки:", text="-")
            if not ok:
                return
            address = address.strip() or "-"

            statuses_list = [s['name'] for s in db_statuses]
            default_status = status_map.get("Новый", db_statuses[0]['status_id'])
            default_idx = next(
                (i for i, s in enumerate(db_statuses) if s['status_id'] == default_status),
                0,
            )
            status_name, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Статус:", statuses_list, default_idx, False
            )
            if not ok or not status_name:
                return

            order_id = run_query(
                "INSERT INTO Orders (user_id, status_id, address, order_date) VALUES (%s, %s, %s, CURDATE())",
                (client_items[client_label]['user_id'], status_map[status_name], address),
            )
            run_query(
                "INSERT INTO OrderItems (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                (order_id, product['product_id'], qty),
            )
            run_query(
                "UPDATE Products SET quantity = quantity - %s WHERE product_id = %s",
                (qty, product['product_id']),
            )

            QMessageBox.information(d, "Успешно", f"Заказ #{order_id} добавлен")
            self.load_product()
            load()

        cb.currentTextChanged.connect(load)
        lst.itemDoubleClicked.connect(change)
        if self.role == 'admin':
            add_order_btn.clicked.connect(add_order)
        load()
        d.exec()