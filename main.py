```python
import os
import json
from kivy.utils import platform

if platform not in ("android", "ios"):
    from kivy.config import Config
    Config.set("graphics", "width", "380")
    Config.set("graphics", "height", "720")

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from kivy.network.urlrequest import UrlRequest
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

Window.clearcolor = (1, 1, 1, 1)

# Replace with your live Render/cloud URL when deploying to Android
API_BASE = os.environ.get("API_BASE", "http://127.0.0.1:5000")


class SmartCanteenApp(App):
    def build(self):
        self.title = "Smart Canteen 360"
        self.student_id = ""
        self.cart = {}
        self.data = {
            "crowd": 12,
            "avg_service_time": 2,
            "menu": {
                "Veg Sandwich": 40,
                "Samosa": 15,
                "Poha": 25,
                "Tea": 10,
                "Coffee": 20,
                "Veg Burger": 60,
            }
        }
        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(10)
        )
        self.show_login()
        return self.root_layout

    def clear_screen(self):
        self.root_layout.clear_widgets()

    def make_button(self, text, callback, bg_color=(0.09, 0.39, 0.24, 1)):
        btn = Button(
            text=text,
            size_hint_y=None,
            height=dp(44),
            background_normal="",
            background_color=bg_color,
            color=(1, 1, 1, 1),
            bold=True,
            font_size="15sp"
        )
        btn.bind(on_release=callback)
        return btn

    def student_card(self, title, subtitle, action, button_text="OPEN"):
        card = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(6),
            size_hint_y=None,
            height=dp(115)
        )
        with card.canvas.before:
            Color(0.94, 0.97, 0.94, 1)
            bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[15])

        card.bind(
            pos=lambda obj, val: setattr(bg, "pos", val),
            size=lambda obj, val: setattr(bg, "size", val)
        )

        card.add_widget(Label(
            text=title,
            color=(0.08, 0.30, 0.20, 1),
            bold=True,
            font_size="18sp"
        ))
        card.add_widget(Label(
            text=subtitle,
            color=(0.25, 0.35, 0.28, 1),
            font_size="14sp"
        ))
        card.add_widget(self.make_button(button_text, action))
        return card

    # --- LIVE BACKEND SYNC ---
    def sync_from_server(self, on_done=None):
        def on_success(req, result):
            if isinstance(result, dict):
                self.data.update(result)
            if on_done:
                on_done()

        def on_error(req, error):
            if on_done:
                on_done()

        UrlRequest(
            f"{API_BASE}/api/status",
            on_success=on_success,
            on_error=on_error,
            on_failure=on_error
        )

    # --- SCREENS ---
    def show_login(self, *args):
        self.clear_screen()
        self.root_layout.add_widget(Label(
            text="SMART CANTEEN 360\nNutan College",
            halign="center",
            font_size="24sp",
            bold=True,
            color=(0.08, 0.35, 0.22, 1),
            size_hint_y=None,
            height=dp(100)
        ))

        self.id_input = TextInput(
            hint_text="Enter Student ID (e.g., STU-101)",
            multiline=False,
            size_hint_y=None,
            height=dp(48),
            font_size="16sp"
        )
        self.root_layout.add_widget(self.id_input)

        def do_login(instance):
            entered = self.id_input.text.strip()
            if entered:
                self.student_id = entered
                self.sync_from_server(on_done=self.show_dashboard)

        self.root_layout.add_widget(self.make_button("Login to Canteen", do_login))

    def show_dashboard(self, *args):
        self.clear_screen()

        self.root_layout.add_widget(Label(
            text="SMART CANTEEN 360",
            font_size="24sp",
            bold=True,
            color=(0.08, 0.35, 0.22, 1),
            size_hint_y=None,
            height=dp(50)
        ))

        self.root_layout.add_widget(Label(
            text=f"Welcome, {self.student_id}",
            font_size="17sp",
            color=(0.15, 0.25, 0.20, 1),
            size_hint_y=None,
            height=dp(30)
        ))

        crowd = self.data["crowd"]
        wait = crowd * self.data["avg_service_time"]
        if crowd < 10:
            status = "LOW CROWD"
        elif crowd < 25:
            status = "MODERATE CROWD"
        else:
            status = "HIGH CROWD"

        self.root_layout.add_widget(Label(
            text=(
                f"LIVE CANTEEN STATUS\n"
                f"People Waiting: {crowd}\n"
                f"Estimated Waiting Time: {wait} minutes\n"
                f"Status: {status}"
            ),
            halign="center",
            font_size="15sp",
            color=(0.08, 0.30, 0.20, 1),
            size_hint_y=None,
            height=dp(105)
        ))

        self.root_layout.add_widget(
            self.student_card("Order Food", "Explore today's canteen menu", self.show_menu, "VIEW MENU")
        )
        self.root_layout.add_widget(
            self.student_card("My Cart", f"{sum(self.cart.values())} items in cart", self.show_cart, "VIEW CART")
        )
        self.root_layout.add_widget(
            self.student_card("My Orders", "Track your food order", self.show_my_orders, "TRACK ORDER")
        )
        self.root_layout.add_widget(
            self.make_button(
                "Refresh Live Status",
                lambda x: self.sync_from_server(self.show_dashboard),
                (0.2, 0.5, 0.35, 1)
            )
        )
        self.root_layout.add_widget(
            self.make_button("Logout", self.show_login, (0.5, 0.2, 0.2, 1))
        )

    def show_menu(self, *args):
        self.clear_screen()
        self.root_layout.add_widget(Label(
            text="TODAY'S FOOD MENU",
            font_size="22sp",
            bold=True,
            color=(0.08, 0.35, 0.22, 1),
            size_hint_y=None,
            height=dp(45)
        ))

        scroll = ScrollView()
        food_list = GridLayout(cols=1, spacing=dp(10), padding=dp(5), size_hint_y=None)
        food_list.bind(minimum_height=food_list.setter("height"))

        for food, price in self.data["menu"].items():
            row = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(8))
            qty = self.cart.get(food, 0)
            label_text = f"{food} — ₹{price}" + (f"  (In Cart: {qty})" if qty else "")
            row.add_widget(Label(
                text=label_text,
                font_size="16sp",
                color=(0.08, 0.30, 0.20, 1)
            ))
            row.add_widget(self.make_button(
                "ADD +",
                lambda instance, f=food: self.add_to_cart(f)
            ))
            food_list.add_widget(row)

        scroll.add_widget(food_list)
        self.root_layout.add_widget(scroll)
        self.root_layout.add_widget(self.make_button(f"View Cart ({sum(self.cart.values())})", self.show_cart))
        self.root_layout.add_widget(self.make_button("Back Home", self.show_dashboard))

    def add_to_cart(self, food):
        self.cart[food] = self.cart.get(food, 0) + 1
        self.show_menu()

    def show_cart(self, *args):
        self.clear_screen()
        self.root_layout.add_widget(Label(
            text="MY CART",
            font_size="22sp",
            bold=True,
            color=(0.08, 0.35, 0.22, 1),
            size_hint_y=None,
            height=dp(45)
        ))

        if not self.cart:
            self.root_layout.add_widget(Label(
                text="Your cart is empty.",
                color=(0.3, 0.3, 0.3, 1),
                font_size="16sp"
            ))
        else:
            total = 0
            for item, qty in list(self.cart.items()):
                price = self.data["menu"].get(item, 0)
                sub = price * qty
                total += sub
                row = BoxLayout(size_hint_y=None, height=dp(45))
                row.add_widget(Label(
                    text=f"{item} x{qty} = ₹{sub}",
                    color=(0.08, 0.30, 0.20, 1),
                    font_size="16sp"
                ))
                row.add_widget(self.make_button(
                    "Remove",
                    lambda inst, i=item: self.remove_from_cart(i),
                    (0.6, 0.2, 0.2, 1)
                ))
                self.root_layout.add_widget(row)

            self.root_layout.add_widget(Label(
                text=f"Total Amount: ₹{total}",
                bold=True,
                font_size="19sp",
                color=(0.08, 0.35, 0.22, 1),
                size_hint_y=None,
                height=dp(45)
            ))
            self.root_layout.add_widget(self.make_button("Place Order", self.place_order))

        self.root_layout.add_widget(self.make_button("Back to Menu", self.show_menu))
        self.root_layout.add_widget(self.make_button("Back Home", self.show_dashboard))

    def remove_from_cart(self, item):
        if item in self.cart:
            del self.cart[item]
        self.show_cart()

    def place_order(self, *args):
        payload = json.dumps({"student_id": self.student_id, "cart": self.cart})
        headers = {"Content-type": "application/json"}
