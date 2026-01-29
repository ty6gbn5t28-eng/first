#!/usr/bin/env python3
"""
PDF Preview and Recognition Tool
Позволяет выбрать PDF файл, показать превью и распознать текст
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import fitz  # PyMuPDF
import pytesseract
import io
import threading


class PDFPreviewApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Preview & Recognition")
        self.root.geometry("900x700")

        self.pdf_document = None
        self.current_page = 0
        self.total_pages = 0
        self.pdf_path = None
        self.preview_image = None

        self.setup_ui()

    def setup_ui(self):
        # Верхняя панель с кнопками
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)

        self.btn_select = ttk.Button(top_frame, text="Выбрать PDF", command=self.select_pdf)
        self.btn_select.pack(side=tk.LEFT, padx=5)

        self.file_label = ttk.Label(top_frame, text="Файл не выбран")
        self.file_label.pack(side=tk.LEFT, padx=10)

        # Навигация по страницам
        nav_frame = ttk.Frame(self.root, padding="5")
        nav_frame.pack(fill=tk.X)

        self.btn_prev = ttk.Button(nav_frame, text="◀ Назад", command=self.prev_page, state=tk.DISABLED)
        self.btn_prev.pack(side=tk.LEFT, padx=5)

        self.page_label = ttk.Label(nav_frame, text="Страница: 0/0")
        self.page_label.pack(side=tk.LEFT, padx=10)

        self.btn_next = ttk.Button(nav_frame, text="Вперёд ▶", command=self.next_page, state=tk.DISABLED)
        self.btn_next.pack(side=tk.LEFT, padx=5)

        # Область превью
        preview_frame = ttk.LabelFrame(self.root, text="Превью", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Canvas со скроллом для превью
        self.canvas = tk.Canvas(preview_frame, bg="gray")
        scrollbar_y = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollbar_x = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)

        self.canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Нижняя панель с кнопками действий
        action_frame = ttk.Frame(self.root, padding="10")
        action_frame.pack(fill=tk.X)

        self.btn_recognize = ttk.Button(action_frame, text="🔍 Распознать", command=self.recognize_text, state=tk.DISABLED)
        self.btn_recognize.pack(side=tk.LEFT, padx=5)

        self.btn_retry = ttk.Button(action_frame, text="🔄 Повторить", command=self.retry, state=tk.DISABLED)
        self.btn_retry.pack(side=tk.LEFT, padx=5)

        self.btn_cancel = ttk.Button(action_frame, text="❌ Отменить", command=self.cancel)
        self.btn_cancel.pack(side=tk.LEFT, padx=5)

        # Область для результата распознавания
        result_frame = ttk.LabelFrame(self.root, text="Результат распознавания", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.result_text = tk.Text(result_frame, height=8, wrap=tk.WORD)
        result_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=result_scrollbar.set)

        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # Статус бар
        self.status_var = tk.StringVar(value="Готово")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def select_pdf(self):
        """Выбор PDF файла"""
        file_path = filedialog.askopenfilename(
            title="Выберите PDF файл",
            filetypes=[("PDF файлы", "*.pdf"), ("Все файлы", "*.*")]
        )

        if file_path:
            self.load_pdf(file_path)

    def load_pdf(self, file_path):
        """Загрузка PDF файла"""
        try:
            if self.pdf_document:
                self.pdf_document.close()

            self.pdf_document = fitz.open(file_path)
            self.pdf_path = file_path
            self.total_pages = len(self.pdf_document)
            self.current_page = 0

            # Обновляем интерфейс
            filename = file_path.split("/")[-1]
            self.file_label.config(text=f"Файл: {filename}")
            self.update_page_label()
            self.show_page()

            # Активируем кнопки
            self.btn_recognize.config(state=tk.NORMAL)
            self.btn_retry.config(state=tk.NORMAL)
            self.update_nav_buttons()

            self.status_var.set(f"Загружен: {filename} ({self.total_pages} стр.)")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось открыть PDF:\n{e}")

    def show_page(self):
        """Отображение текущей страницы"""
        if not self.pdf_document:
            return

        try:
            page = self.pdf_document[self.current_page]

            # Рендерим страницу в изображение
            zoom = 1.5  # Масштаб
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)

            # Конвертируем в PIL Image
            img_data = pix.tobytes("ppm")
            img = Image.open(io.BytesIO(img_data))

            # Конвертируем в PhotoImage для tkinter
            self.preview_image = ImageTk.PhotoImage(img)

            # Очищаем canvas и показываем изображение
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.preview_image)
            self.canvas.configure(scrollregion=(0, 0, img.width, img.height))

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отобразить страницу:\n{e}")

    def update_page_label(self):
        """Обновление метки страницы"""
        self.page_label.config(text=f"Страница: {self.current_page + 1}/{self.total_pages}")

    def update_nav_buttons(self):
        """Обновление состояния кнопок навигации"""
        self.btn_prev.config(state=tk.NORMAL if self.current_page > 0 else tk.DISABLED)
        self.btn_next.config(state=tk.NORMAL if self.current_page < self.total_pages - 1 else tk.DISABLED)

    def prev_page(self):
        """Предыдущая страница"""
        if self.current_page > 0:
            self.current_page -= 1
            self.show_page()
            self.update_page_label()
            self.update_nav_buttons()

    def next_page(self):
        """Следующая страница"""
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.show_page()
            self.update_page_label()
            self.update_nav_buttons()

    def recognize_text(self):
        """Распознавание текста (OCR)"""
        if not self.pdf_document:
            return

        self.status_var.set("Распознавание...")
        self.btn_recognize.config(state=tk.DISABLED)

        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self._do_recognition)
        thread.start()

    def _do_recognition(self):
        """Выполнение OCR в отдельном потоке"""
        try:
            page = self.pdf_document[self.current_page]

            # Рендерим страницу с высоким разрешением для OCR
            zoom = 2.0
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)

            # Конвертируем в PIL Image
            img_data = pix.tobytes("ppm")
            img = Image.open(io.BytesIO(img_data))

            # Распознаём текст
            text = pytesseract.image_to_string(img, lang='rus+eng')

            # Обновляем UI в главном потоке
            self.root.after(0, lambda: self._show_recognition_result(text))

        except Exception as e:
            self.root.after(0, lambda: self._show_recognition_error(str(e)))

    def _show_recognition_result(self, text):
        """Показ результата распознавания"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, text if text.strip() else "(Текст не найден)")
        self.btn_recognize.config(state=tk.NORMAL)
        self.status_var.set("Распознавание завершено")

    def _show_recognition_error(self, error):
        """Показ ошибки распознавания"""
        self.btn_recognize.config(state=tk.NORMAL)
        self.status_var.set("Ошибка распознавания")
        messagebox.showerror("Ошибка OCR", f"Не удалось распознать текст:\n{error}")

    def retry(self):
        """Повторить - перезагрузить файл"""
        if self.pdf_path:
            self.result_text.delete(1.0, tk.END)
            self.load_pdf(self.pdf_path)
            self.status_var.set("Файл перезагружен")

    def cancel(self):
        """Отмена - закрыть документ"""
        if self.pdf_document:
            self.pdf_document.close()
            self.pdf_document = None

        self.pdf_path = None
        self.current_page = 0
        self.total_pages = 0

        # Очищаем интерфейс
        self.canvas.delete("all")
        self.result_text.delete(1.0, tk.END)
        self.file_label.config(text="Файл не выбран")
        self.page_label.config(text="Страница: 0/0")

        # Деактивируем кнопки
        self.btn_recognize.config(state=tk.DISABLED)
        self.btn_retry.config(state=tk.DISABLED)
        self.btn_prev.config(state=tk.DISABLED)
        self.btn_next.config(state=tk.DISABLED)

        self.status_var.set("Готово")


def main():
    root = tk.Tk()
    app = PDFPreviewApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
