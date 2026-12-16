import customtkinter as ctk
import re
import math
from exchangerate_dev import ExchangeRateClient
from ThemeandLanguage import THEMES, TRANSLATIONS

class CalcSuite:

    def __init__(self):
        self.expression = ""
        self.history_items = []
        self.decimals = 2
        self.current_theme = "dark"
        self.current_lang = "en"
        self.active_page = "calculator"
        self.last_rate_info = None
        self.last_conversion_error = None
        self.client = ExchangeRateClient()
        self.pages = {}
        self.nav_buttons = {}
        self.labels = []
        self.sub_labels = []
        self.cards = []
        self.calc_buttons = []

        ctk.set_appearance_mode(self.current_theme)

        self.window = ctk.CTk()
        self.window.title(self.t("window_title"))
        self.window.geometry("500x680")
        self.window.configure(fg_color=THEMES[self.current_theme]["window_bg"])
        self.window.resizable(False, False)

        self.create_navigation()

        self.container = ctk.CTkFrame(
            self.window, fg_color="transparent"
        )
        self.container.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        self.create_pages()
        self.show_page("calculator")
        self.apply_theme()
        self.apply_language()

    def t(self, key):
        return TRANSLATIONS[self.current_lang].get(key, key)

    def create_navigation(self):
        t = THEMES[self.current_theme]
        self.navigation_frame = ctk.CTkFrame(
            self.window, fg_color=t["page_bg"],
            corner_radius=18, border_width=1, border_color=t["page_border"]
        )
        self.navigation_frame.pack(fill="x", padx=20, pady=(15, 5))

        page_keys = {
            "calculator": "nav_calculator",
            "currency": "nav_currency",
            "history": "nav_history",
            "settings": "nav_settings"
        }

        for col, (page_name, text_key) in enumerate(page_keys.items()):
            self.navigation_frame.grid_columnconfigure(col, weight=1)
            btn = ctk.CTkButton(
                self.navigation_frame, text=self.t(text_key), height=36,
                corner_radius=12, font=("Arial", 13, "bold"),
                command=lambda p=page_name: self.show_page(p)
            )
            btn.grid(row=0, column=col, padx=5, pady=6, sticky="ew")
            self.nav_buttons[page_name] = btn

    def create_pages(self):
        t = THEMES[self.current_theme]
        for page_name in ["calculator", "currency", "history", "settings"]:
            page = ctk.CTkFrame(
                self.container, width=420, height=565,
                corner_radius=30, fg_color=t["page_bg"],
                border_width=1, border_color=t["page_border"]
            )
            self.pages[page_name] = page

        self.calculator_page(self.pages["calculator"])
        self.currency_page(self.pages["currency"])
        self.history_page(self.pages["history"])
        self.settings_page(self.pages["settings"])

    def show_page(self, page_name):
        self.active_page = page_name
        for page in self.pages.values():
            page.place_forget()

        self.pages[page_name].place(relx=0.5, rely=0.5, anchor="center")

        if page_name == "history":
            self.refresh_history()

        self.update_nav_buttons()

    def update_nav_buttons(self):
        t = THEMES[self.current_theme]
        for name, btn in self.nav_buttons.items():
            if name == self.active_page:
                btn.configure(
                    fg_color=t["nav_active_bg"],
                    hover_color=t["nav_active_hover"],
                    text_color=t["nav_active_text"]
                )
            else:
                btn.configure(
                    fg_color=t["nav_btn_bg"],
                    hover_color=t["nav_btn_hover"],
                    text_color=t["text_main"]
                )

    def add_history(self, entry_text):
        self.history_items.insert(0, entry_text)
        if len(self.history_items) > 50:
            self.history_items.pop()

    def calculator_page(self, parent):
        t = THEMES[self.current_theme]
        self.calc_title_lbl = ctk.CTkLabel(
            parent, text=self.t("calc_title"),
            font=("Arial", 19, "bold"), text_color=t["text_main"]
        )
        self.calc_title_lbl.place(x=25, y=20)
        self.labels.append(self.calc_title_lbl)

        self.display_frame = ctk.CTkFrame(
            parent, width=370, height=130,
            corner_radius=24, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"]
        )
        self.display_frame.place(x=25, y=75)
        self.cards.append(self.display_frame)

        self.display = ctk.CTkLabel(
            self.display_frame, text="0",
            font=("Arial", 42), text_color=t["text_display"],
            anchor="e"
        )
        self.display.place(relx=0.95, rely=0.55, anchor="e")

        self.backspace_btn = ctk.CTkButton(
            self.display_frame, text="⌫", width=55, height=42,
            corner_radius=15, fg_color=t["sec_btn_bg"],
            hover_color=t["sec_btn_hover"], border_width=1,
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"],
            font=("Arial", 20), command=self.delete_last
        )
        self.backspace_btn.place(x=12, y=10)

        keypad = ctk.CTkFrame(
            parent, width=390, height=300,
            fg_color="transparent"
        )
        keypad.place(x=10, y=215)

        buttons = [
            ["AC", "+/-", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", ".", "="]
        ]

        for col in range(4):
            keypad.grid_columnconfigure(col, weight=1, uniform="a")

        for row, items in enumerate(buttons):
            for col, value in enumerate(items):

                if value in ["÷", "×", "-", "+", "="]:
                    kind = "op"
                elif value == "AC":
                    kind = "ac"
                else:
                    kind = "num"

                button = ctk.CTkButton(
                    keypad, text=value, width=80, height=58,
                    corner_radius=25, border_width=1,
                    font=("Arial", 20),
                    command=lambda v=value: self.button_click(v)
                )
                self.calc_buttons.append((button, kind))

                if value == "0":
                    button.grid(
                        row=row, column=0, columnspan=2,
                        padx=5, pady=5, sticky="ew"
                    )

                elif row == 4:
                    button.grid(
                        row=row, column=col + 1,
                        padx=5, pady=5, sticky="ew"
                    )

                else:
                    button.grid(
                        row=row, column=col,
                        padx=5, pady=5, sticky="ew"
                    )

    def currency_page(self, parent):
        t = THEMES[self.current_theme]
        try:
            self.currencies = [
                f"{c.code} — {c.name}"
                for c in self.client.currencies().currencies
            ]
        except Exception:
            self.currencies = ["SAR — Saudi Riyal", "USD — US Dollar", "EUR — Euro"]

        self.curr_title_lbl = ctk.CTkLabel(
            parent, text=self.t("curr_title"),
            font=("Arial", 19, "bold"), text_color=t["text_main"]
        )
        self.curr_title_lbl.place(x=25, y=20)
        self.labels.append(self.curr_title_lbl)

        self.amount_lbl = ctk.CTkLabel(
            parent, text=self.t("amount"),
            font=("Arial", 13), text_color=t["text_sub"]
        )
        self.amount_lbl.place(x=25, y=60)
        self.sub_labels.append(self.amount_lbl)

        self.amount_entry = ctk.CTkEntry(
            parent, width=370, height=38,
            corner_radius=14, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"],
            text_color=t["text_display"], font=("Arial", 15)
        )
        self.amount_entry.insert(0, "100.00")
        self.amount_entry.place(x=25, y=84)

        self.from_lbl = ctk.CTkLabel(
            parent, text=self.t("from_curr"),
            font=("Arial", 13), text_color=t["text_sub"]
        )
        self.from_lbl.place(x=25, y=134)
        self.sub_labels.append(self.from_lbl)

        self.from_combo = ctk.CTkComboBox(
            parent, values=self.currencies,
            width=370, height=36, corner_radius=14,
            fg_color=t["card_bg"], border_width=1,
            border_color=t["card_border"], button_color=t["sec_btn_bg"],
            dropdown_fg_color=t["page_bg"], text_color=t["text_display"]
        )
        self.from_combo.set(self.find_currency("SAR"))
        self.from_combo.place(x=25, y=158)

        self.swap_button = ctk.CTkButton(
            parent, text=self.t("swap"), width=95, height=30,
            corner_radius=12, fg_color=t["sec_btn_bg"],
            hover_color=t["sec_btn_hover"], border_width=1,
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"],
            font=("Arial", 13), command=self.swap_currencies
        )
        self.swap_button.place(x=162, y=204)

        self.to_lbl = ctk.CTkLabel(
            parent, text=self.t("to_curr"),
            font=("Arial", 13), text_color=t["text_sub"]
        )
        self.to_lbl.place(x=25, y=242)
        self.sub_labels.append(self.to_lbl)

        self.to_combo = ctk.CTkComboBox(
            parent, values=self.currencies,
            width=370, height=36, corner_radius=14,
            fg_color=t["card_bg"], border_width=1,
            border_color=t["card_border"], button_color=t["sec_btn_bg"],
            dropdown_fg_color=t["page_bg"], text_color=t["text_display"]
        )
        self.to_combo.set(self.find_currency("USD"))
        self.to_combo.place(x=25, y=266)

        self.result_box = ctk.CTkFrame(
            parent, width=370, height=110,
            corner_radius=20, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"]
        )
        self.result_box.place(x=25, y=320)
        self.cards.append(self.result_box)

        self.result_label = ctk.CTkLabel(
            self.result_box, text="—",
            font=("Arial", 26, "bold"), text_color=t["nav_active_bg"]
        )
        self.result_label.place(relx=0.5, y=36, anchor="center")

        self.rate_label = ctk.CTkLabel(
            self.result_box, text=self.t("rate_placeholder"),
            font=("Arial", 11), text_color=t["text_sub"]
        )
        self.rate_label.place(relx=0.5, y=76, anchor="center")

        self.convert_button = ctk.CTkButton(
            parent, text=self.t("convert"), width=370, height=42,
            corner_radius=16, fg_color=t["op_btn_bg"],
            hover_color=t["op_btn_hover"], border_width=1,
            border_color=t["op_btn_border"], text_color=t["op_btn_text"],
            font=("Arial", 15, "bold"), command=self.convert_currency
        )
        self.convert_button.place(x=25, y=450)

    def history_page(self, parent):
        t = THEMES[self.current_theme]
        self.history_title_lbl = ctk.CTkLabel(
            parent, text=self.t("history_title"),
            font=("Arial", 19, "bold"), text_color=t["text_main"]
        )
        self.history_title_lbl.place(x=25, y=20)
        self.labels.append(self.history_title_lbl)

        self.clear_history_btn = ctk.CTkButton(
            parent, text=self.t("clear"), width=75, height=32,
            corner_radius=12, fg_color=t["sec_btn_bg"],
            hover_color=t["sec_btn_hover"], border_width=1,
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"],
            font=("Arial", 13), command=self.clear_history
        )
        self.clear_history_btn.place(x=320, y=20)

        self.history_box = ctk.CTkTextbox(
            parent, width=370, height=455,
            corner_radius=20, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"],
            text_color=t["text_main"], font=("Arial", 14),
            state="disabled"
        )
        self.history_box.place(x=25, y=70)

    def refresh_history(self):
        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", "end")
        if self.history_items:
            self.history_box.insert("1.0", "\n\n".join(self.history_items))
        else:
            self.history_box.insert("1.0", self.t("no_history"))
        self.history_box.configure(state="disabled")

    def clear_history(self):
        self.history_items.clear()
        self.refresh_history()

    def settings_page(self, parent):
        t = THEMES[self.current_theme]
        self.settings_title_lbl = ctk.CTkLabel(
            parent, text=self.t("settings_title"),
            font=("Arial", 19, "bold"), text_color=t["text_main"]
        )
        self.settings_title_lbl.place(x=25, y=20)
        self.labels.append(self.settings_title_lbl)

        theme_card = ctk.CTkFrame(
            parent, width=370, height=85,
            corner_radius=20, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"]
        )
        theme_card.place(x=25, y=70)
        self.cards.append(theme_card)

        self.theme_lbl = ctk.CTkLabel(
            theme_card, text=self.t("appearance_mode"),
            font=("Arial", 14, "bold"), text_color=t["text_main"]
        )
        self.theme_lbl.place(x=18, y=12)
        self.labels.append(self.theme_lbl)

        self.theme_menu = ctk.CTkOptionMenu(
            theme_card, values=["Dark", "Light"],
            width=140, height=32, corner_radius=10,
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"],
            text_color=t["text_main"], command=self.change_theme
        )
        self.theme_menu.set("Dark")
        self.theme_menu.place(x=212, y=40)

        decimals_card = ctk.CTkFrame(
            parent, width=370, height=85,
            corner_radius=20, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"]
        )
        decimals_card.place(x=25, y=170)
        self.cards.append(decimals_card)

        self.decimals_lbl = ctk.CTkLabel(
            decimals_card, text=self.t("currency_decimals"),
            font=("Arial", 14, "bold"), text_color=t["text_main"]
        )
        self.decimals_lbl.place(x=18, y=12)
        self.labels.append(self.decimals_lbl)

        self.decimals_menu = ctk.CTkOptionMenu(
            decimals_card, values=["2", "3", "4"],
            width=140, height=32, corner_radius=10,
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"],
            text_color=t["text_main"], command=self.change_decimals
        )
        self.decimals_menu.set(str(self.decimals))
        self.decimals_menu.place(x=212, y=40)

        language_card = ctk.CTkFrame(
            parent, width=370, height=85,
            corner_radius=20, fg_color=t["card_bg"],
            border_width=1, border_color=t["card_border"]
        )
        language_card.place(x=25, y=270)
        self.cards.append(language_card)

        self.language_lbl = ctk.CTkLabel(
            language_card, text=self.t("language"),
            font=("Arial", 14, "bold"), text_color=t["text_main"]
        )
        self.language_lbl.place(x=18, y=12)
        self.labels.append(self.language_lbl)

        self.language_menu = ctk.CTkOptionMenu(
            language_card, values=["English", "العربية"],
            width=140, height=32, corner_radius=10,
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"],
            text_color=t["text_main"], command=self.change_language
        )
        self.language_menu.set("English")
        self.language_menu.place(x=212, y=40)

    def change_language(self, choice):
        self.current_lang = "ar" if choice == "العربية" else "en"
        self.apply_language()

    def apply_language(self):
        self.window.title(self.t("window_title"))

        page_keys = {
            "calculator": "nav_calculator",
            "currency": "nav_currency",
            "history": "nav_history",
            "settings": "nav_settings"
        }
        for page_name, text_key in page_keys.items():
            if page_name in self.nav_buttons:
                self.nav_buttons[page_name].configure(text=self.t(text_key))

        self.calc_title_lbl.configure(text=self.t("calc_title"))
        self.curr_title_lbl.configure(text=self.t("curr_title"))
        self.amount_lbl.configure(text=self.t("amount"))
        self.from_lbl.configure(text=self.t("from_curr"))
        self.swap_button.configure(text=self.t("swap"))
        self.to_lbl.configure(text=self.t("to_curr"))
        self.convert_button.configure(text=self.t("convert"))

        if self.last_rate_info:
            from_code, rate, to_code, updated_at = self.last_rate_info
            self.rate_label.configure(
                text=f"1 {from_code} = {rate} {to_code} • {self.t('updated')}: {updated_at}"
            )
        elif self.last_conversion_error:
            main_key, sub_key = self.last_conversion_error
            self.result_label.configure(text=self.t(main_key))
            self.rate_label.configure(text=self.t(sub_key))
        else:
            self.rate_label.configure(text=self.t("rate_placeholder"))

        self.history_title_lbl.configure(text=self.t("history_title"))
        self.clear_history_btn.configure(text=self.t("clear"))
        if self.active_page == "history":
            self.refresh_history()

        self.settings_title_lbl.configure(text=self.t("settings_title"))
        self.theme_lbl.configure(text=self.t("appearance_mode"))
        self.decimals_lbl.configure(text=self.t("currency_decimals"))
        self.language_lbl.configure(text=self.t("language"))

    def change_theme(self, mode):
        self.current_theme = mode.lower()
        ctk.set_appearance_mode(self.current_theme)
        self.apply_theme()

    def apply_theme(self):
        t = THEMES[self.current_theme]
        self.window.configure(fg_color=t["window_bg"])
        self.navigation_frame.configure(fg_color=t["page_bg"], border_color=t["page_border"])

        for page in self.pages.values():
            page.configure(fg_color=t["page_bg"], border_color=t["page_border"])

        for card in self.cards:
            card.configure(fg_color=t["card_bg"], border_color=t["card_border"])

        for lbl in self.labels:
            lbl.configure(text_color=t["text_main"])

        for lbl in self.sub_labels:
            lbl.configure(text_color=t["text_sub"])

        self.display.configure(text_color=t["text_display"])
        self.backspace_btn.configure(
            fg_color=t["sec_btn_bg"], hover_color=t["sec_btn_hover"],
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"]
        )

        for btn, kind in self.calc_buttons:
            btn.configure(
                fg_color=t[f"{kind}_btn_bg"],
                hover_color=t[f"{kind}_btn_hover"],
                border_color=t[f"{kind}_btn_border"],
                text_color=t[f"{kind}_btn_text"]
            )

        self.amount_entry.configure(
            fg_color=t["card_bg"], border_color=t["card_border"], text_color=t["text_display"]
        )
        self.from_combo.configure(
            fg_color=t["card_bg"], border_color=t["card_border"],
            button_color=t["sec_btn_bg"], dropdown_fg_color=t["page_bg"],
            text_color=t["text_display"]
        )
        self.to_combo.configure(
            fg_color=t["card_bg"], border_color=t["card_border"],
            button_color=t["sec_btn_bg"], dropdown_fg_color=t["page_bg"],
            text_color=t["text_display"]
        )
        self.swap_button.configure(
            fg_color=t["sec_btn_bg"], hover_color=t["sec_btn_hover"],
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"]
        )
        self.result_label.configure(text_color=t["nav_active_bg"])
        self.rate_label.configure(text_color=t["text_sub"])
        self.convert_button.configure(
            fg_color=t["op_btn_bg"], hover_color=t["op_btn_hover"],
            border_color=t["op_btn_border"], text_color=t["op_btn_text"]
        )

        self.clear_history_btn.configure(
            fg_color=t["sec_btn_bg"], hover_color=t["sec_btn_hover"],
            border_color=t["sec_btn_border"], text_color=t["sec_btn_text"]
        )
        self.history_box.configure(
            fg_color=t["card_bg"], border_color=t["card_border"], text_color=t["text_main"]
        )

        self.theme_menu.configure(
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"], text_color=t["text_main"]
        )
        self.decimals_menu.configure(
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"], text_color=t["text_main"]
        )
        self.language_menu.configure(
            fg_color=t["sec_btn_bg"], button_color=t["sec_btn_hover"], text_color=t["text_main"]
        )

        self.update_nav_buttons()

    def change_decimals(self, value):
        self.decimals = int(value)

    def find_currency(self, code):
        for item in self.currencies:
            if item.startswith(code + " "):
                return item
        return self.currencies[0]

    def swap_currencies(self):
        from_val = self.from_combo.get()
        to_val = self.to_combo.get()
        self.from_combo.set(to_val)
        self.to_combo.set(from_val)

    def convert_currency(self):
        raw_amount = self.amount_entry.get().strip()

        try:
            amount = float(raw_amount)
        except ValueError:
            self.last_rate_info = None
            self.last_conversion_error = ("invalid_amount", "enter_valid_num")
            self.result_label.configure(text=self.t("invalid_amount"))
            self.rate_label.configure(text=self.t("enter_valid_num"))
            return

        if not math.isfinite(amount) or amount < 0:
            self.last_rate_info = None
            self.last_conversion_error = ("invalid_amount", "non_negative")
            self.result_label.configure(text=self.t("invalid_amount"))
            self.rate_label.configure(text=self.t("non_negative"))
            return

        from_code = self.from_combo.get().split(" — ")[0].strip()
        to_code = self.to_combo.get().split(" — ")[0].strip()

        try:
            res = self.client.convert(
                from_currency=from_code,
                to_currency=to_code,
                amount=amount
            )
            self.last_conversion_error = None
            self.last_rate_info = (from_code, res.rate, to_code, res.data_updated_at)
            converted_text = f"{res.converted:.{self.decimals}f} {to_code}"
            self.result_label.configure(text=converted_text)
            self.rate_label.configure(
                text=f"1 {from_code} = {res.rate} {to_code} • {self.t('updated')}: {res.data_updated_at}"
            )
            self.add_history(f"{amount:g} {from_code} = {converted_text}")
        except Exception:
            self.last_rate_info = None
            self.last_conversion_error = ("conversion_failed", "check_connection")
            self.result_label.configure(text=self.t("conversion_failed"))
            self.rate_label.configure(text=self.t("check_connection"))

    def button_click(self, value):
        operators = "+-×÷"

        if value == "AC":
            self.expression = ""

        elif value == "=":
            try:
                raw_expr = self.expression
                res_val = format(calculate(raw_expr), ".12g")
                self.expression = res_val
                if raw_expr:
                    self.add_history(f"{raw_expr} = {res_val}")
            except (ValueError, ZeroDivisionError, OverflowError):
                self.expression = "Error"

        elif value == "+/-":
            match = re.search(
                r'\d+(?:\.\d*)?|\.\d+', self.expression
            )

            if self.expression.endswith(operators):
                if self.expression[-1] in "×÷":
                    self.expression += "-"
                elif self.expression[-1] == "-":
                    self.expression = self.expression[:-1]
                else:
                    self.expression += "-"

            elif match and match.end() == len(self.expression):
                start = match.start()

                if start and self.expression[start - 1] == "-":
                    self.expression = (
                        self.expression[:start - 1]
                        + self.expression[start:]
                    )
                else:
                    self.expression = (
                        self.expression[:start]
                        + "-"
                        + self.expression[start:]
                    )

        elif value == ".":
            number = re.split(
                r'[+\-×÷]', self.expression
            )[-1]

            if not number or number.endswith("%"):
                self.expression += "0."
            elif "." not in number:
                self.expression += "."

        elif value in operators:
            if not self.expression:
                if value == "-":
                    self.expression = "-"

            elif self.expression[-1] in operators:
                if value == "-" and self.expression[-1] in "×÷":
                    self.expression += "-"
                else:
                    self.expression = self.expression[:-1] + value

            else:
                self.expression += value

        elif value == "%":
            if self.expression and self.expression[-1].isdigit():
                self.expression += "%"

        else:
            if self.expression == "Error":
                self.expression = ""

            if self.expression.endswith("%"):
                self.expression += "×"

            self.expression += value

        self.update_display()

    def delete_last(self):
        if self.expression == "Error":
            self.expression = ""
        else:
            self.expression = self.expression[:-1]

        self.update_display()

    def update_display(self):
        self.display.configure(
            text=self.expression if self.expression else "0"
        )


def calculate(expression):
    expression = expression.replace("×", "*").replace("÷", "/")
    tokens = re.findall(r'\d+(?:\.\d*)?|\.\d+|[+\-*/%]', expression)

    if ''.join(tokens) != expression:
        raise ValueError

    pos = 0

    def factor():
        nonlocal pos

        sign = 1
        while pos < len(tokens) and tokens[pos] in ("+", "-"):
            if tokens[pos] == "-":
                sign *= -1
            pos += 1

        if pos >= len(tokens):
            raise ValueError

        value = float(tokens[pos])
        pos += 1

        if pos < len(tokens) and tokens[pos] == "%":
            value /= 100
            pos += 1
            return sign * value, True

        return sign * value, False

    def term():
        nonlocal pos
        value, percent = factor()

        while pos < len(tokens) and tokens[pos] in ("*", "/"):
            op = tokens[pos]
            pos += 1
            right, _ = factor()

            if op == "*":
                value *= right
            else:
                value /= right

            percent = False

        return value, percent

    def expression_value():
        nonlocal pos
        value, _ = term()

        while pos < len(tokens) and tokens[pos] in ("+", "-"):
            op = tokens[pos]
            pos += 1
            right, percent = term()

            if percent:
                right *= value

            value = value + right if op == "+" else value - right

        return value

    result = expression_value()

    if pos != len(tokens) or not math.isfinite(result):
        raise ValueError

    return result


if __name__ == "__main__":
    app = CalcSuite()
    app.window.mainloop()
