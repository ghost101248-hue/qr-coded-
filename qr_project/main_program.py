import customtkinter as ctk
import qrcode
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
import os
from datetime import datetime

# Настройка темы
ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")


class QRGeneratorApp:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Генератор QR-кодов")
        self.window.geometry("900x650")
        self.window.minsize(800, 600)

        self.current_qr_image = None
        self.current_preview = None
        self.save_path = os.path.expanduser("~/Pictures")
        
        # Фиксированный размер модуля
        self.box_size = 10

        self.setup_ui()
        
    def setup_ui(self):
        """Создание интерфейса"""
        
        # Основной контейнер
        self.main_frame = ctk.CTkFrame(self.window)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Левая панель - настройки
        self.left_frame = ctk.CTkFrame(self.main_frame, width=320)
        self.left_frame.pack(side="left", fill="both", expand=False, padx=(0, 5))
        self.left_frame.pack_propagate(False)

        # Правая панель - предпросмотр
        self.right_frame = ctk.CTkFrame(self.main_frame)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

        # ===== ЛЕВАЯ ПАНЕЛЬ =====
        
        # Заголовок
        self.settings_label = ctk.CTkLabel(
            self.left_frame, 
            text="Настройки QR-кода", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.settings_label.pack(pady=(15, 10))

        # Выбор пресета
        self.preset_label = ctk.CTkLabel(
            self.left_frame, 
            text="Тип данных:", 
            font=ctk.CTkFont(size=14)
        )
        self.preset_label.pack(pady=(5, 0), anchor="w", padx=15)

        self.preset_var = ctk.StringVar(value="Текст/Ссылка")
        self.preset_combo = ctk.CTkComboBox(
            self.left_frame,
            values=[
                "Текст/Ссылка",
                "Wi-Fi сеть",
                "Email",
                "Телефон/SMS",
                "Геолокация",
                "Контакт vCard"
            ],
            variable=self.preset_var,
            command=self.on_preset_change,
            width=280
        )
        self.preset_combo.pack(pady=(5, 15), padx=15)

        # Контейнер для полей ввода и подписей
        self.inputs_frame = ctk.CTkScrollableFrame(self.left_frame, height=200)
        self.inputs_frame.pack(fill="both", expand=True, padx=15, pady=5)

        # Словари для хранения виджетов
        self.input_widgets = {}  # для полей ввода
        self.labels = []  # для подписей

        # Создаем поля для первого пресета
        self.create_text_preset_fields()

        # Разделитель
        self.separator = ctk.CTkFrame(self.left_frame, height=2, fg_color="gray30")
        self.separator.pack(fill="x", padx=15, pady=15)

        # Настройки внешнего вида
        self.appearance_label = ctk.CTkLabel(
            self.left_frame, 
            text="Настройки внешнего вида", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.appearance_label.pack(pady=(5, 10))

        # Уровень коррекции - ВЕРТИКАЛЬНОЕ РАСПОЛОЖЕНИЕ
        self.error_label = ctk.CTkLabel(self.left_frame, text="Коррекция ошибок:")
        self.error_label.pack(anchor="w", padx=15, pady=(5, 0))

        self.error_var = ctk.StringVar(value="H")  # По умолчанию H
        
        # Создаем вертикальный фрейм для уровней
        self.error_vertical_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.error_vertical_frame.pack(padx=25, pady=5, anchor="w")
        
        # Все 4 уровня вертикально
        errors = [
            ("L (7%) - низкая", "L"),
            ("M (15%) - средняя", "M"),
            ("Q (25%) - высокая", "Q"),
            ("H (30%) - максимальная", "H")
        ]
        
        for text, value in errors:
            rb = ctk.CTkRadioButton(
                self.error_vertical_frame,
                text=text,
                variable=self.error_var,
                value=value,
                command=self.on_param_change
            )
            rb.pack(anchor="w", pady=2)

        # Цвета
        self.colors_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.colors_frame.pack(padx=15, pady=15, fill="x")

        # Цвет кода
        self.fill_color_label = ctk.CTkLabel(self.colors_frame, text="Цвет кода:")
        self.fill_color_label.grid(row=0, column=0, sticky="w", pady=2)

        self.fill_color_var = ctk.StringVar(value="#000000")
        self.fill_color_btn = ctk.CTkButton(
            self.colors_frame,
            text="Выбрать",
            width=80,
            command=lambda: self.choose_color("fill")
        )
        self.fill_color_btn.grid(row=0, column=1, padx=5, pady=2)

        # Предпросмотр цвета кода
        self.fill_color_preview = ctk.CTkFrame(self.colors_frame, width=20, height=20, fg_color="#000000")
        self.fill_color_preview.grid(row=0, column=2, padx=5, pady=2)

        # Цвет фона
        self.bg_color_label = ctk.CTkLabel(self.colors_frame, text="Цвет фона:")
        self.bg_color_label.grid(row=1, column=0, sticky="w", pady=2)

        self.bg_color_var = ctk.StringVar(value="#FFFFFF")
        self.bg_color_btn = ctk.CTkButton(
            self.colors_frame,
            text="Выбрать",
            width=80,
            command=lambda: self.choose_color("bg")
        )
        self.bg_color_btn.grid(row=1, column=1, padx=5, pady=2)

        # Предпросмотр цвета фона
        self.bg_color_preview = ctk.CTkFrame(self.colors_frame, width=20, height=20, fg_color="#FFFFFF")
        self.bg_color_preview.grid(row=1, column=2, padx=5, pady=2)

        # Информация о размере
        self.size_info = ctk.CTkLabel(
            self.left_frame, 
            text="Размер модуля: 10 px (фиксированный)",
            font=ctk.CTkFont(size=12)
        )
        self.size_info.pack(pady=5, padx=15)

        # Кнопки
        self.buttons_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.buttons_frame.pack(pady=15, padx=15, fill="x")

        self.generate_btn = ctk.CTkButton(
            self.buttons_frame,
            text="Сгенерировать QR-код",
            command=self.generate_qr,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.generate_btn.pack(fill="x", pady=5)

        self.save_btn = ctk.CTkButton(
            self.buttons_frame,
            text="Сохранить как...",
            command=self.save_qr,
            height=40,
            state="disabled"
        )
        self.save_btn.pack(fill="x", pady=5)

        # ===== ПРАВАЯ ПАНЕЛЬ =====
        
        self.preview_label = ctk.CTkLabel(
            self.right_frame, 
            text="Предпросмотр", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.preview_label.pack(pady=(15, 10))

        # Рамка для предпросмотра
        self.preview_container = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.preview_container.pack(fill="both", expand=True, padx=20, pady=10)

        # Холст для отображения QR-кода
        self.preview_canvas = ctk.CTkCanvas(
            self.preview_container,
            bg="#2b2b2b" if ctk.get_appearance_mode() == "Dark" else "#f0f0f0",
            highlightthickness=0
        )
        self.preview_canvas.pack(fill="both", expand=True)

        # Информационная метка
        self.info_label = ctk.CTkLabel(
            self.right_frame,
            text="Введите данные и нажмите 'Сгенерировать'",
            wraplength=400,
            font=ctk.CTkFont(size=12)
        )
        self.info_label.pack(pady=10)

        # Привязка изменения размера окна
        self.right_frame.bind("<Configure>", self.on_frame_resize)

    def on_frame_resize(self, event):
        """Обновление размера предпросмотра при изменении окна"""
        if self.current_preview:
            self.update_preview_size()

    def update_preview_size(self):
        """Масштабирование предпросмотра под размер окна"""
        if not self.current_qr_image:
            return

        # Получаем размеры контейнера
        container_width = self.preview_container.winfo_width()
        container_height = self.preview_container.winfo_height()
        
        if container_width <= 1 or container_height <= 1:
            return

        # Вычисляем размер с сохранением пропорций
        img_width, img_height = self.current_qr_image.size
        ratio = min(container_width / img_width, container_height / img_height)
        new_size = (int(img_width * ratio * 0.9), int(img_height * ratio * 0.9))

        # Масштабируем изображение
        preview_img = self.current_qr_image.resize(new_size, Image.Resampling.LANCZOS)
        self.current_preview = ImageTk.PhotoImage(preview_img)

        # Обновляем canvas
        self.preview_canvas.delete("all")
        x = (container_width - new_size[0]) // 2
        y = (container_height - new_size[1]) // 2
        self.preview_canvas.create_image(x, y, anchor="nw", image=self.current_preview)

    # ===== МЕТОДЫ ДЛЯ ПОЛЕЙ ВВОДА =====
    
    def clear_all_fields(self):
        """Полная очистка всех полей и подписей"""
        # Удаляем все подписи
        for label in self.labels:
            label.destroy()
        self.labels.clear()
        
        # Удаляем все поля ввода
        for widget in self.input_widgets.values():
            widget.destroy()
        self.input_widgets.clear()

    def create_text_preset_fields(self):
        self.clear_all_fields()
        
        label = ctk.CTkLabel(self.inputs_frame, text="Текст или ссылка:")
        label.pack(anchor="w", pady=(5, 0))
        self.labels.append(label)
        
        entry = ctk.CTkEntry(self.inputs_frame, placeholder_text="https://example.com")
        entry.pack(fill="x", pady=(0, 10))
        entry.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["text"] = entry

    def create_wifi_preset_fields(self):
        self.clear_all_fields()
        
        # SSID
        label1 = ctk.CTkLabel(self.inputs_frame, text="Название сети (SSID):")
        label1.pack(anchor="w", pady=(5, 0))
        self.labels.append(label1)
        
        entry1 = ctk.CTkEntry(self.inputs_frame)
        entry1.pack(fill="x", pady=(0, 5))
        entry1.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["ssid"] = entry1
        
        # Пароль
        label2 = ctk.CTkLabel(self.inputs_frame, text="Пароль:")
        label2.pack(anchor="w", pady=(5, 0))
        self.labels.append(label2)
        
        entry2 = ctk.CTkEntry(self.inputs_frame, show="*")
        entry2.pack(fill="x", pady=(0, 5))
        entry2.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["password"] = entry2
        
        # Тип шифрования
        label3 = ctk.CTkLabel(self.inputs_frame, text="Тип шифрования:")
        label3.pack(anchor="w", pady=(5, 0))
        self.labels.append(label3)
        
        combo = ctk.CTkComboBox(
            self.inputs_frame, 
            values=["WPA/WPA2", "WEP", "None (открытая)"]
        )
        combo.pack(fill="x", pady=(0, 10))
        combo.configure(command=self.on_param_change)
        self.input_widgets["encryption"] = combo

    def create_email_preset_fields(self):
        self.clear_all_fields()
        
        # Кому
        label1 = ctk.CTkLabel(self.inputs_frame, text="Кому (email):")
        label1.pack(anchor="w", pady=(5, 0))
        self.labels.append(label1)
        
        entry1 = ctk.CTkEntry(self.inputs_frame)
        entry1.pack(fill="x", pady=(0, 5))
        entry1.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["to"] = entry1
        
        # Тема
        label2 = ctk.CTkLabel(self.inputs_frame, text="Тема:")
        label2.pack(anchor="w", pady=(5, 0))
        self.labels.append(label2)
        
        entry2 = ctk.CTkEntry(self.inputs_frame)
        entry2.pack(fill="x", pady=(0, 5))
        entry2.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["subject"] = entry2
        
        # Текст письма
        label3 = ctk.CTkLabel(self.inputs_frame, text="Текст письма:")
        label3.pack(anchor="w", pady=(5, 0))
        self.labels.append(label3)
        
        textbox = ctk.CTkTextbox(self.inputs_frame, height=80)
        textbox.pack(fill="x", pady=(0, 10))
        textbox.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["body"] = textbox

    def create_phone_preset_fields(self):
        self.clear_all_fields()
        
        # Номер телефона
        label1 = ctk.CTkLabel(self.inputs_frame, text="Номер телефона:")
        label1.pack(anchor="w", pady=(5, 0))
        self.labels.append(label1)
        
        entry1 = ctk.CTkEntry(self.inputs_frame, placeholder_text="+71234567890")
        entry1.pack(fill="x", pady=(0, 5))
        entry1.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["phone"] = entry1
        
        # Тип
        label2 = ctk.CTkLabel(self.inputs_frame, text="Тип:")
        label2.pack(anchor="w", pady=(5, 0))
        self.labels.append(label2)
        
        combo = ctk.CTkComboBox(
            self.inputs_frame, 
            values=["Позвонить (tel:)", "Отправить SMS (sms:)"]
        )
        combo.pack(fill="x", pady=(0, 5))
        combo.configure(command=self.on_param_change)
        self.input_widgets["type"] = combo
        
        # Текст SMS
        label3 = ctk.CTkLabel(self.inputs_frame, text="Текст SMS (если нужно):")
        label3.pack(anchor="w", pady=(5, 0))
        self.labels.append(label3)
        
        entry2 = ctk.CTkEntry(self.inputs_frame)
        entry2.pack(fill="x", pady=(0, 10))
        entry2.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["sms_text"] = entry2

    def create_geo_preset_fields(self):
        self.clear_all_fields()
        
        # Широта
        label1 = ctk.CTkLabel(self.inputs_frame, text="Широта (lat):")
        label1.pack(anchor="w", pady=(5, 0))
        self.labels.append(label1)
        
        entry1 = ctk.CTkEntry(self.inputs_frame, placeholder_text="55.7558")
        entry1.pack(fill="x", pady=(0, 5))
        entry1.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["lat"] = entry1
        
        # Долгота
        label2 = ctk.CTkLabel(self.inputs_frame, text="Долгота (lon):")
        label2.pack(anchor="w", pady=(5, 0))
        self.labels.append(label2)
        
        entry2 = ctk.CTkEntry(self.inputs_frame, placeholder_text="37.6176")
        entry2.pack(fill="x", pady=(0, 5))
        entry2.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["lon"] = entry2
        
        # Название места
        label3 = ctk.CTkLabel(self.inputs_frame, text="Название места:")
        label3.pack(anchor="w", pady=(5, 0))
        self.labels.append(label3)
        
        entry3 = ctk.CTkEntry(self.inputs_frame)
        entry3.pack(fill="x", pady=(0, 10))
        entry3.bind("<KeyRelease>", self.on_param_change)
        self.input_widgets["label"] = entry3

    def create_vcard_preset_fields(self):
        self.clear_all_fields()
        
        fields = [
            ("name", "Имя:"),
            ("surname", "Фамилия:"),
            ("org", "Организация:"),
            ("title", "Должность:"),
            ("phone", "Телефон:"),
            ("email", "Email:"),
            ("website", "Сайт:"),
            ("address", "Адрес:")
        ]
        
        for field_id, label_text in fields:
            label = ctk.CTkLabel(self.inputs_frame, text=label_text)
            label.pack(anchor="w", pady=(2, 0))
            self.labels.append(label)
            
            entry = ctk.CTkEntry(self.inputs_frame)
            entry.pack(fill="x", pady=(0, 2))
            entry.bind("<KeyRelease>", self.on_param_change)
            self.input_widgets[field_id] = entry

    def on_preset_change(self, choice):
        """Обработчик смены пресета"""
        presets = {
            "Текст/Ссылка": self.create_text_preset_fields,
            "Wi-Fi сеть": self.create_wifi_preset_fields,
            "Email": self.create_email_preset_fields,
            "Телефон/SMS": self.create_phone_preset_fields,
            "Геолокация": self.create_geo_preset_fields,
            "Контакт vCard": self.create_vcard_preset_fields
        }
        if choice in presets:
            presets[choice]()
        # Сбрасываем последние данные, чтобы старый QR-код не висел
        self._last_data = None

    def choose_color(self, color_type):
        """Выбор цвета через диалог"""
        # Открываем диалог выбора цвета
        current_color = self.fill_color_var.get() if color_type == "fill" else self.bg_color_var.get()
        color_tuple = colorchooser.askcolor(
            title=f"Выберите цвет {'кода' if color_type == 'fill' else 'фона'}",
            initialcolor=current_color
        )
        
        # color_tuple возвращает ((R,G,B), '#RRGGBB') или None если отмена
        if color_tuple and color_tuple[1]:
            hex_color = color_tuple[1]
            if color_type == "fill":
                self.fill_color_var.set(hex_color)
                self.fill_color_preview.configure(fg_color=hex_color)
            else:
                self.bg_color_var.set(hex_color)
                self.bg_color_preview.configure(fg_color=hex_color)
            
            # Если есть данные, обновляем QR-код
            if hasattr(self, '_last_data') and self._last_data:
                self.generate_qr()

    def on_param_change(self, *args):
        """Автоматическая генерация при изменении"""
        if hasattr(self, '_after_id'):
            self.window.after_cancel(self._after_id)
        self._after_id = self.window.after(800, self.generate_qr)

    def get_qr_data(self):
        """Сбор данных из полей"""
        preset = self.preset_var.get()
        
        try:
            if preset == "Текст/Ссылка":
                return self.input_widgets.get("text", ctk.CTkEntry(self.inputs_frame)).get()
            
            elif preset == "Wi-Fi сеть":
                ssid = self.input_widgets.get("ssid", ctk.CTkEntry(self.inputs_frame)).get()
                password = self.input_widgets.get("password", ctk.CTkEntry(self.inputs_frame)).get()
                enc = self.input_widgets.get("encryption", ctk.CTkComboBox(self.inputs_frame)).get()
                
                enc_map = {"WPA/WPA2": "WPA", "WEP": "WEP", "None (открытая)": "nopass"}
                enc_type = enc_map.get(enc, "WPA")
                
                return f"WIFI:S:{ssid};T:{enc_type};P:{password};;"
            
            elif preset == "Email":
                to = self.input_widgets.get("to", ctk.CTkEntry(self.inputs_frame)).get()
                subject = self.input_widgets.get("subject", ctk.CTkEntry(self.inputs_frame)).get()
                body = self.input_widgets.get("body", ctk.CTkTextbox(self.inputs_frame)).get("1.0", "end-1c")
                
                return f"mailto:{to}?subject={subject}&body={body}"
            
            elif preset == "Телефон/SMS":
                phone = self.input_widgets.get("phone", ctk.CTkEntry(self.inputs_frame)).get()
                msg_type = self.input_widgets.get("type", ctk.CTkComboBox(self.inputs_frame)).get()
                sms_text = self.input_widgets.get("sms_text", ctk.CTkEntry(self.inputs_frame)).get()
                
                if "SMS" in msg_type and sms_text:
                    return f"SMSTO:{phone}:{sms_text}"
                else:
                    return f"tel:{phone}"
            
            elif preset == "Геолокация":
                lat = self.input_widgets.get("lat", ctk.CTkEntry(self.inputs_frame)).get()
                lon = self.input_widgets.get("lon", ctk.CTkEntry(self.inputs_frame)).get()
                label = self.input_widgets.get("label", ctk.CTkEntry(self.inputs_frame)).get()
                
                if lat and lon:
                    if label:
                        return f"geo:{lat},{lon}({label})"
                    else:
                        return f"geo:{lat},{lon}"
            
            elif preset == "Контакт vCard":
                name = self.input_widgets.get("name", "").get()
                surname = self.input_widgets.get("surname", "").get()
                org = self.input_widgets.get("org", "").get()
                title = self.input_widgets.get("title", "").get()
                phone = self.input_widgets.get("phone", "").get()
                email = self.input_widgets.get("email", "").get()
                website = self.input_widgets.get("website", "").get()
                address = self.input_widgets.get("address", "").get()
                
                vcard = "BEGIN:VCARD\nVERSION:3.0\n"
                if name or surname:
                    vcard += f"N:{surname};{name};;;\n"
                    vcard += f"FN:{name} {surname}\n".strip()
                if org:
                    vcard += f"ORG:{org}\n"
                if title:
                    vcard += f"TITLE:{title}\n"
                if phone:
                    vcard += f"TEL:{phone}\n"
                if email:
                    vcard += f"EMAIL:{email}\n"
                if website:
                    vcard += f"URL:{website}\n"
                if address:
                    vcard += f"ADR:{address}\n"
                vcard += "END:VCARD"
                
                return vcard
            
        except Exception:
            pass
        return ""

    def generate_qr(self):
        """Генерация QR-кода"""
        data = self.get_qr_data()
        
        if not data:
            self.info_label.configure(text="Введите данные для генерации")
            return

        try:
            # Сохраняем данные для последующего обновления
            self._last_data = data
            
            # Создание QR-кода
            qr = qrcode.QRCode(
                version=None,
                error_correction={
                    "L": qrcode.constants.ERROR_CORRECT_L,
                    "M": qrcode.constants.ERROR_CORRECT_M,
                    "Q": qrcode.constants.ERROR_CORRECT_Q,
                    "H": qrcode.constants.ERROR_CORRECT_H
                }[self.error_var.get()],
                box_size=self.box_size,
                border=2
            )
            
            qr.add_data(data)
            qr.make(fit=True)

            # Получаем цвета из переменных
            fill_color = self.fill_color_var.get()
            back_color = self.bg_color_var.get()

            # Создание изображения
            self.current_qr_image = qr.make_image(
                fill_color=fill_color,
                back_color=back_color
            )

            # Обновление предпросмотра
            self.update_preview_size()
            
            self.info_label.configure(
                text=f"✓ QR-код сгенерирован!\nТип: {self.preset_var.get()}\nКоррекция: {self.error_var.get()}"
            )
            
            self.save_btn.configure(state="normal")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сгенерировать QR-код:\n{str(e)}")
            self.info_label.configure(text="Ошибка генерации")

    def save_qr(self):
        """Сохранение QR-кода"""
        if not self.current_qr_image:
            return

        default_name = f"qrcode_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        default_path = os.path.join(self.save_path, default_name)

        file_path = filedialog.asksaveasfilename(
            initialdir=self.save_path,
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")]
        )

        if file_path:
            try:
                self.current_qr_image.save(file_path)
                self.save_path = os.path.dirname(file_path)
                messagebox.showinfo("Успех", f"QR-код сохранён:\n{file_path}")
                self.info_label.configure(text=f"✓ Сохранено")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{str(e)}")

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = QRGeneratorApp()
    app.run()