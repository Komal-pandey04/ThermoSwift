"""
main.py
ThermoSwift Pro — a premium desktop temperature converter.
Built entirely with Python, CustomTkinter, and tkinter.

Run:
    python main.py

Package as a standalone executable:
    pyinstaller --onefile --windowed main.py
"""

import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from converter import (
    convert_temperature,
    get_temperature_status,
    format_result,
    ConversionError,
    VALID_UNITS,
    UNIT_SYMBOLS,
)
from utils import (
    load_history,
    save_history,
    clear_history,
    export_history_csv,
    calculate_statistics,
    show_random_fact,
    load_settings,
    save_settings,
    reset_settings,
    now_string,
)

# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
BG_COLOR = "#0A0A0A"
CARD_COLOR = "#161616"
CARD_COLOR_LIGHT = "#1E1E1E"
PRIMARY = "#FF7A00"
PRIMARY_HOVER = "#E56D00"
SECONDARY = "#2979FF"
SECONDARY_HOVER = "#1F5FDB"
TEXT_COLOR = "#FFFFFF"
SUBTEXT_COLOR = "#A0A0A0"
SUCCESS_COLOR = "#00C853"
ERROR_COLOR = "#FF5252"
BORDER_COLOR = "#262626"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")


class ThermoSwiftPro(ctk.CTk):
    """Main application window for ThermoSwift Pro."""

    def __init__(self):
        super().__init__()

        self.settings = load_settings()
        ctk.set_appearance_mode(self.settings.get("appearance_mode", "Dark"))

        self.title("ThermoSwift Pro")
        self.geometry("480x860")
        self.minsize(420, 700)
        self.configure(fg_color=BG_COLOR)

        self.decimal_precision = self.settings.get("decimal_precision", 2)
        self.base_font_size = self.settings.get("font_size", 14)

        self.from_unit = tk.StringVar(value="Celsius")
        self.to_unit = tk.StringVar(value="Fahrenheit")
        self.last_result_text = ""

        self._build_layout()
        self._bind_shortcuts()
        self.refresh_history_display()
        self.refresh_stats()

    # ------------------------------------------------------------------
    # Layout construction
    # ------------------------------------------------------------------
    def _build_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_header()

        self.scroll_area = ctk.CTkScrollableFrame(
            self, fg_color="transparent", scrollbar_button_color=BORDER_COLOR,
            scrollbar_button_hover_color=PRIMARY,
        )
        self.scroll_area.grid(row=1, column=0, sticky="nsew", padx=16, pady=(4, 16))
        self.scroll_area.grid_columnconfigure(0, weight=1)

        self._build_converter_card(self.scroll_area).grid(
            row=0, column=0, sticky="ew", pady=(0, 16)
        )
        self._build_presets(self.scroll_area).grid(
            row=1, column=0, sticky="ew", pady=(0, 16)
        )
        self._build_history_card(self.scroll_area).grid(
            row=2, column=0, sticky="ew", pady=(0, 16)
        )
        self._build_stats_panel(self.scroll_area).grid(
            row=3, column=0, sticky="ew", pady=(0, 16)
        )
        self._build_fact_card(self.scroll_area).grid(
            row=4, column=0, sticky="ew", pady=(0, 4)
        )

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color=BG_COLOR, height=64, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 4))
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="🌡 THERMOSWIFT PRO",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=TEXT_COLOR,
        )
        title.grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        self.theme_btn = ctk.CTkButton(
            btn_frame, text="☾", width=36, height=36, corner_radius=18,
            fg_color=CARD_COLOR, hover_color=BORDER_COLOR, text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=16), command=self.toggle_theme,
        )
        self.theme_btn.grid(row=0, column=0, padx=(0, 8))

        settings_btn = ctk.CTkButton(
            btn_frame, text="⚙", width=36, height=36, corner_radius=18,
            fg_color=CARD_COLOR, hover_color=BORDER_COLOR, text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=16), command=self.open_settings_window,
        )
        settings_btn.grid(row=0, column=1)

    # ------------------------------------------------------------------
    # Converter card
    # ------------------------------------------------------------------
    def _build_converter_card(self, parent):
        card = ctk.CTkFrame(
            parent, fg_color=CARD_COLOR, corner_radius=20,
            border_width=1, border_color=BORDER_COLOR,
        )
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(2, weight=1)

        pad = {"padx": 20}

        ctk.CTkLabel(
            card, text="Temperature Converter",
            font=ctk.CTkFont(size=15, weight="bold"), text_color=TEXT_COLOR,
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=20, pady=(18, 4))

        # Input entry
        self.input_entry = ctk.CTkEntry(
            card, placeholder_text="Enter temperature value",
            font=ctk.CTkFont(size=22, weight="bold"),
            height=54, corner_radius=14, fg_color="#0F0F0F",
            border_color=BORDER_COLOR, border_width=1, text_color=TEXT_COLOR,
            justify="center",
        )
        self.input_entry.grid(row=1, column=0, columnspan=3, sticky="ew", padx=20, pady=(6, 14))
        self.input_entry.bind("<Return>", lambda e: self.perform_conversion())

        # From / Swap / To
        self.from_menu = ctk.CTkOptionMenu(
            card, values=list(VALID_UNITS), variable=self.from_unit,
            fg_color="#0F0F0F", button_color=SECONDARY, button_hover_color=SECONDARY_HOVER,
            text_color=TEXT_COLOR, corner_radius=12, height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            dropdown_fg_color=CARD_COLOR, dropdown_hover_color=BORDER_COLOR,
        )
        self.from_menu.grid(row=2, column=0, sticky="ew", padx=(20, 6))

        self.swap_btn = ctk.CTkButton(
            card, text="⇄", width=42, height=42, corner_radius=21,
            fg_color=PRIMARY, hover_color=PRIMARY_HOVER, text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=18, weight="bold"), command=self.swap_units,
        )
        self.swap_btn.grid(row=2, column=1, padx=6)

        self.to_menu = ctk.CTkOptionMenu(
            card, values=list(VALID_UNITS), variable=self.to_unit,
            fg_color="#0F0F0F", button_color=SECONDARY, button_hover_color=SECONDARY_HOVER,
            text_color=TEXT_COLOR, corner_radius=12, height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            dropdown_fg_color=CARD_COLOR, dropdown_hover_color=BORDER_COLOR,
        )
        self.to_menu.grid(row=2, column=2, sticky="ew", padx=(6, 20))
        self.to_unit.set("Fahrenheit")

        # Convert button
        self.convert_btn = ctk.CTkButton(
            card, text="Convert", height=48, corner_radius=14,
            fg_color=PRIMARY, hover_color=PRIMARY_HOVER, text_color="#0A0A0A",
            font=ctk.CTkFont(size=15, weight="bold"), command=self.perform_conversion,
        )
        self.convert_btn.grid(row=3, column=0, columnspan=3, sticky="ew", padx=20, pady=(18, 8))

        # Output display
        output_frame = ctk.CTkFrame(card, fg_color="#0F0F0F", corner_radius=16)
        output_frame.grid(row=4, column=0, columnspan=3, sticky="ew", padx=20, pady=(6, 6))
        output_frame.grid_columnconfigure(0, weight=1)

        self.output_label = ctk.CTkLabel(
            output_frame, text="—",
            font=ctk.CTkFont(size=36, weight="bold"), text_color=SUBTEXT_COLOR,
        )
        self.output_label.grid(row=0, column=0, pady=(18, 4))

        self.status_badge = ctk.CTkLabel(
            output_frame, text="", font=ctk.CTkFont(size=13, weight="bold"),
            text_color=TEXT_COLOR, fg_color="transparent", corner_radius=10,
        )
        self.status_badge.grid(row=1, column=0, pady=(0, 16))

        # Error / info line
        self.error_label = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=12), text_color=ERROR_COLOR,
        )
        self.error_label.grid(row=5, column=0, columnspan=3, sticky="w", padx=22, pady=(0, 4))

        # Copy result button
        self.copy_btn = ctk.CTkButton(
            card, text="📋 Copy Result", height=36, corner_radius=12,
            fg_color="transparent", hover_color=BORDER_COLOR, text_color=SUBTEXT_COLOR,
            border_width=1, border_color=BORDER_COLOR,
            font=ctk.CTkFont(size=12), command=self.copy_result_action,
        )
        self.copy_btn.grid(row=6, column=0, columnspan=3, sticky="ew", padx=20, pady=(4, 18))

        return card

    # ------------------------------------------------------------------
    # Quick presets
    # ------------------------------------------------------------------
    def _build_presets(self, parent):
        card = ctk.CTkFrame(parent, fg_color="transparent")
        for i in range(4):
            card.grid_columnconfigure(i, weight=1)

        presets = [
            ("❄ Freezing", 0),
            ("🌤 Room Temp", 25),
            ("🌡 Body Temp", 37),
            ("🔥 Boiling", 100),
        ]

        for i, (label, value) in enumerate(presets):
            btn = ctk.CTkButton(
                card, text=label, height=42, corner_radius=12,
                fg_color=CARD_COLOR, hover_color=BORDER_COLOR, text_color=TEXT_COLOR,
                border_width=1, border_color=BORDER_COLOR,
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda v=value: self.load_preset(v),
            )
            btn.grid(row=0, column=i, sticky="ew", padx=4)

        return card

    def load_preset(self, celsius_value):
        self.from_unit.set("Celsius")
        self.input_entry.delete(0, "end")
        self.input_entry.insert(0, str(celsius_value))
        self.perform_conversion()

    # ------------------------------------------------------------------
    # History card
    # ------------------------------------------------------------------
    def _build_history_card(self, parent):
        card = ctk.CTkFrame(
            parent, fg_color=CARD_COLOR, corner_radius=20,
            border_width=1, border_color=BORDER_COLOR,
        )
        card.grid_columnconfigure(0, weight=1)

        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 6))
        header_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header_row, text="Recent Conversions",
            font=ctk.CTkFont(size=15, weight="bold"), text_color=TEXT_COLOR,
        ).grid(row=0, column=0, sticky="w")

        clear_btn = ctk.CTkButton(
            header_row, text="Clear", width=64, height=28, corner_radius=10,
            fg_color="transparent", hover_color=BORDER_COLOR, text_color=ERROR_COLOR,
            border_width=1, border_color=ERROR_COLOR,
            font=ctk.CTkFont(size=11, weight="bold"), command=self.clear_history_action,
        )
        clear_btn.grid(row=0, column=1, sticky="e", padx=(0, 6))

        export_btn = ctk.CTkButton(
            header_row, text="Export CSV", width=88, height=28, corner_radius=10,
            fg_color="transparent", hover_color=BORDER_COLOR, text_color=SECONDARY,
            border_width=1, border_color=SECONDARY,
            font=ctk.CTkFont(size=11, weight="bold"), command=self.export_csv_action,
        )
        export_btn.grid(row=0, column=2, sticky="e")

        self.history_list_frame = ctk.CTkFrame(card, fg_color="transparent")
        self.history_list_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 16))
        self.history_list_frame.grid_columnconfigure(0, weight=1)

        return card

    def refresh_history_display(self):
        for widget in self.history_list_frame.winfo_children():
            widget.destroy()

        history = load_history()

        if not history:
            ctk.CTkLabel(
                self.history_list_frame, text="No conversions yet — try one above!",
                font=ctk.CTkFont(size=12), text_color=SUBTEXT_COLOR,
            ).grid(row=0, column=0, sticky="w", padx=8, pady=8)
            return

        for i, entry in enumerate(history[:6]):
            row = ctk.CTkFrame(self.history_list_frame, fg_color="#0F0F0F", corner_radius=10)
            row.grid(row=i, column=0, sticky="ew", padx=8, pady=4)
            row.grid_columnconfigure(0, weight=1)

            from_sym = UNIT_SYMBOLS.get(entry.get("from_unit", ""), "")
            to_sym = UNIT_SYMBOLS.get(entry.get("to_unit", ""), "")
            text = f"{entry.get('input_value')}{from_sym}  →  {entry.get('output_value')}{to_sym}"

            ctk.CTkLabel(
                row, text=text, font=ctk.CTkFont(size=13, weight="bold"),
                text_color=TEXT_COLOR,
            ).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 0))

            ctk.CTkLabel(
                row, text=entry.get("timestamp", ""), font=ctk.CTkFont(size=10),
                text_color=SUBTEXT_COLOR,
            ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

    def clear_history_action(self):
        clear_history()
        self.refresh_history_display()
        self.refresh_stats()
        self._flash_info("History cleared.")

    def export_csv_action(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="thermoswift_history.csv",
        )
        if not path:
            return
        success = export_history_csv(path)
        if success:
            self._flash_info(f"History exported to {path}")
        else:
            self._flash_error("Could not export history.")

    # ------------------------------------------------------------------
    # Statistics panel
    # ------------------------------------------------------------------
    def _build_stats_panel(self, parent):
        card = ctk.CTkFrame(
            parent, fg_color=CARD_COLOR, corner_radius=20,
            border_width=1, border_color=BORDER_COLOR,
        )
        card.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            card, text="Statistics", font=ctk.CTkFont(size=15, weight="bold"),
            text_color=TEXT_COLOR,
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=20, pady=(18, 10))

        self.stat_total = self._make_stat_block(card, "Total", "0", 1, 0)
        self.stat_scale = self._make_stat_block(card, "Top Scale", "—", 1, 1)
        self.stat_last = self._make_stat_block(card, "Last Used", "—", 1, 2)

        return card

    def _make_stat_block(self, parent, title, value, row, col):
        block = ctk.CTkFrame(parent, fg_color="#0F0F0F", corner_radius=14)
        block.grid(row=row, column=col, sticky="ew", padx=8, pady=(0, 18))

        value_label = ctk.CTkLabel(
            block, text=value, font=ctk.CTkFont(size=16, weight="bold"),
            text_color=PRIMARY,
        )
        value_label.grid(row=0, column=0, padx=10, pady=(12, 0))

        ctk.CTkLabel(
            block, text=title, font=ctk.CTkFont(size=10), text_color=SUBTEXT_COLOR,
        ).grid(row=1, column=0, padx=10, pady=(0, 12))

        return value_label

    def refresh_stats(self):
        stats = calculate_statistics()
        self.stat_total.configure(text=str(stats["total_conversions"]))
        self.stat_scale.configure(text=str(stats["most_used_scale"]))
        last = stats["last_conversion_time"]
        if last and last != "—":
            last = last.split(" ")[1] if " " in last else last
        self.stat_last.configure(text=last)

    # ------------------------------------------------------------------
    # Fact card
    # ------------------------------------------------------------------
    def _build_fact_card(self, parent):
        card = ctk.CTkFrame(
            parent, fg_color=CARD_COLOR, corner_radius=20,
            border_width=1, border_color=BORDER_COLOR,
        )
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 6))
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row, text="💡 Did You Know?", font=ctk.CTkFont(size=15, weight="bold"),
            text_color=TEXT_COLOR,
        ).grid(row=0, column=0, sticky="w")

        refresh_btn = ctk.CTkButton(
            top_row, text="🔄", width=32, height=32, corner_radius=16,
            fg_color="#0F0F0F", hover_color=BORDER_COLOR, text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=14), command=self.refresh_fact,
        )
        refresh_btn.grid(row=0, column=1, sticky="e")

        self.fact_label = ctk.CTkLabel(
            card, text=show_random_fact(), font=ctk.CTkFont(size=13),
            text_color=SUBTEXT_COLOR, wraplength=380, justify="left",
        )
        self.fact_label.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 18))

        return card

    def refresh_fact(self):
        self.fact_label.configure(text=show_random_fact())

    # ------------------------------------------------------------------
    # Conversion logic
    # ------------------------------------------------------------------
    def perform_conversion(self):
        self.error_label.configure(text="")
        raw_value = self.input_entry.get().strip()

        if raw_value == "":
            self._flash_error("Please enter a temperature value.")
            return

        from_u = self.from_unit.get()
        to_u = self.to_unit.get()

        try:
            value = float(raw_value)
            result = convert_temperature(value, from_u, to_u)
        except (ConversionError, ValueError) as e:
            self._flash_error(str(e) if str(e) else "Invalid input. Please enter a number.")
            return

        formatted = format_result(result, self.decimal_precision)
        symbol = UNIT_SYMBOLS.get(to_u, "")
        self.last_result_text = f"{formatted}{symbol}"

        emoji, label, color = get_temperature_status(value, from_u)
        self.status_badge.configure(text=f"{emoji}  {label}", text_color=color)

        self._animate_output_update(f"{formatted}{symbol}")
        self._pulse_button(self.convert_btn)

        entry = {
            "timestamp": now_string(),
            "input_value": raw_value,
            "from_unit": from_u,
            "output_value": formatted,
            "to_unit": to_u,
        }
        save_history(entry)
        self.refresh_history_display()
        self.refresh_stats()

    def swap_units(self):
        f, t = self.from_unit.get(), self.to_unit.get()
        self.from_unit.set(t)
        self.to_unit.set(f)
        self._spin_swap_button()
        if self.output_label.cget("text") != "—":
            self.perform_conversion()

    # ------------------------------------------------------------------
    # Animations
    # ------------------------------------------------------------------
    def _animate_output_update(self, new_text):
        """Fade the output label out and back in with the new value."""
        steps = ["#0F0F0F", "#333333", "#666666", "#999999", TEXT_COLOR]

        def step(i=0):
            if i == 2:
                self.output_label.configure(text=new_text)
            if i < len(steps):
                self.output_label.configure(text_color=steps[i])
                self.after(35, lambda: step(i + 1))

        step()

    def _pulse_button(self, button):
        """Briefly brighten then restore a button color to simulate a press pulse."""
        original = PRIMARY

        def restore():
            button.configure(fg_color=original)

        button.configure(fg_color="#FFA347")
        self.after(120, restore)

    def _spin_swap_button(self):
        frames = ["⇄", "⇅", "⇄"]

        def step(i=0):
            if i < len(frames):
                self.swap_btn.configure(text=frames[i])
                self.after(80, lambda: step(i + 1))

        step()

    def _flash_error(self, message):
        self.error_label.configure(text=f"⚠ {message}", text_color=ERROR_COLOR)

    def _flash_info(self, message):
        self.error_label.configure(text=f"✓ {message}", text_color=SUCCESS_COLOR)
        self.after(2500, lambda: self.error_label.configure(text=""))

    # ------------------------------------------------------------------
    # Copy to clipboard
    # ------------------------------------------------------------------
    def copy_result_action(self):
        if not self.last_result_text:
            self._flash_error("Nothing to copy yet — convert a value first.")
            return
        self.clipboard_clear()
        self.clipboard_append(self.last_result_text)
        self.update()
        self._flash_info(f"Copied '{self.last_result_text}' to clipboard.")

    # ------------------------------------------------------------------
    # Theme
    # ------------------------------------------------------------------
    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        new_mode = "Light" if current == "Dark" else "Dark"
        ctk.set_appearance_mode(new_mode)
        self.theme_btn.configure(text="☀" if new_mode == "Light" else "☾")
        self.settings["appearance_mode"] = new_mode
        save_settings(self.settings)

    # ------------------------------------------------------------------
    # Settings window
    # ------------------------------------------------------------------
    def open_settings_window(self):
        win = ctk.CTkToplevel(self)
        win.title("Settings")
        win.geometry("340x420")
        win.configure(fg_color=BG_COLOR)
        win.resizable(False, False)
        win.grab_set()
        win.transient(self)

        ctk.CTkLabel(
            win, text="⚙ Settings", font=ctk.CTkFont(size=18, weight="bold"),
            text_color=TEXT_COLOR,
        ).pack(pady=(20, 16))

        # Appearance mode
        ctk.CTkLabel(win, text="Appearance Mode", text_color=SUBTEXT_COLOR,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=24)
        appearance_menu = ctk.CTkOptionMenu(
            win, values=["Dark", "Light", "System"],
            command=self._change_appearance,
            fg_color=CARD_COLOR, button_color=SECONDARY,
        )
        appearance_menu.set(ctk.get_appearance_mode())
        appearance_menu.pack(fill="x", padx=24, pady=(6, 16))

        # Font size
        ctk.CTkLabel(win, text=f"Font Size: {self.base_font_size}", text_color=SUBTEXT_COLOR,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=24)
        font_label = win.winfo_children()[-1]

        def on_font_change(v):
            size = int(float(v))
            self.base_font_size = size
            font_label.configure(text=f"Font Size: {size}")
            self.settings["font_size"] = size
            save_settings(self.settings)

        font_slider = ctk.CTkSlider(
            win, from_=10, to=22, number_of_steps=12, command=on_font_change,
            progress_color=PRIMARY, button_color=PRIMARY, button_hover_color=PRIMARY_HOVER,
        )
        font_slider.set(self.base_font_size)
        font_slider.pack(fill="x", padx=24, pady=(6, 16))

        # Decimal precision
        ctk.CTkLabel(win, text="Decimal Precision", text_color=SUBTEXT_COLOR,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=24)
        precision_menu = ctk.CTkOptionMenu(
            win, values=["0", "1", "2", "3", "4"],
            command=self._change_precision,
            fg_color=CARD_COLOR, button_color=SECONDARY,
        )
        precision_menu.set(str(self.decimal_precision))
        precision_menu.pack(fill="x", padx=24, pady=(6, 24))

        # Reset app
        reset_btn = ctk.CTkButton(
            win, text="Reset App", fg_color=ERROR_COLOR, hover_color="#C41E1E",
            text_color=TEXT_COLOR, corner_radius=12, height=40,
            command=lambda: self._reset_app(win),
        )
        reset_btn.pack(fill="x", padx=24, pady=(10, 8))

        close_btn = ctk.CTkButton(
            win, text="Close", fg_color="transparent", hover_color=BORDER_COLOR,
            border_width=1, border_color=BORDER_COLOR, text_color=TEXT_COLOR,
            corner_radius=12, height=36, command=win.destroy,
        )
        close_btn.pack(fill="x", padx=24, pady=(0, 8))

    def _change_appearance(self, mode):
        ctk.set_appearance_mode(mode)
        self.theme_btn.configure(text="☀" if mode == "Light" else "☾")
        self.settings["appearance_mode"] = mode
        save_settings(self.settings)

    def _change_precision(self, value):
        self.decimal_precision = int(value)
        self.settings["decimal_precision"] = self.decimal_precision
        save_settings(self.settings)

    def _reset_app(self, settings_window):
        self.settings = reset_settings()
        ctk.set_appearance_mode(self.settings["appearance_mode"])
        self.decimal_precision = self.settings["decimal_precision"]
        self.base_font_size = self.settings["font_size"]
        self.input_entry.delete(0, "end")
        self.output_label.configure(text="—", text_color=SUBTEXT_COLOR)
        self.status_badge.configure(text="")
        self.last_result_text = ""
        self.refresh_history_display()
        self.refresh_stats()
        settings_window.destroy()
        self._flash_info("App reset to defaults.")

    # ------------------------------------------------------------------
    # Keyboard shortcuts
    # ------------------------------------------------------------------
    def _bind_shortcuts(self):
        self.bind("<Return>", lambda e: self.perform_conversion())
        self.bind("<Control-s>", lambda e: self.swap_units())
        self.bind("<Control-r>", lambda e: self.refresh_fact())
        self.bind("<Control-Shift-C>", lambda e: self.copy_result_action())
        self.bind("<Escape>", lambda e: self.input_entry.focus_set())


if __name__ == "__main__":
    app = ThermoSwiftPro()
    app.mainloop()
