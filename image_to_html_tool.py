import flet as ft
import base64
import urllib.request
import os
import pyperclip

# המרת תמונה לטקסט    

class ImageToHtmlToolFlet:
    def __init__(self, page,refresh_view=None):
        self.page = page
        self.refresh_view = refresh_view

        self.url_edit = ft.TextField(
            label="הדבק נתיב קובץ או קישור מקוון לתמונה",
            width=400,
            on_change=self.on_text_changed
        )
        self.add_files_button = ft.ElevatedButton(
            "בחר קובץ דרך סייר הקבצים",
            on_click=self.open_file_dialog
        )
        self.convert_btn = ft.ElevatedButton(
            "המר",
            on_click=self.convert_image,
            disabled=True
        )
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.copy_btn = ft.ElevatedButton(
            "העתק קוד HTML",
            on_click=self.copy_to_clipboard,
            disabled=True
        )
        self.success_label = ft.Text("ההמרה בוצעה בהצלחה!", visible=False, size=20, weight="bold", color=ft.Colors.BLUE_700)
        self.copied_label = ft.Text("הטקסט הועתק ללוח, ניתן להדביקו במסמך", visible=False, size=18, color=ft.Colors.GREEN_700)
        self.convert_new_button = ft.ElevatedButton(
            "המרת תמונה נוספת",
            on_click=self.reset_for_new_convert,
            visible=False
        )

        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.img_data = None
        self.html_code = ""
        self.file_picker = ft.FilePicker(on_result=self.on_file_picked)
        page.overlay.append(self.file_picker)

        self.layout = ft.Column([
            ft.Text("לפניך מספר אפשרויות לבחירת התמונה\nבחר אחת מהן", size=18, text_align=ft.TextAlign.CENTER),
            ft.Text("הדבק נתיב קובץ, קישור מקוון או בחר קובץ מהמחשב", size=15, text_align=ft.TextAlign.CENTER),
            self.url_edit,
            self.add_files_button,
            self.convert_btn,
            self.success_label,
            self.copy_btn,
            self.copied_label,
            self.convert_new_button,
            self.result_text
        ], spacing=14)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def on_text_changed(self, e):
        text = self.url_edit.value.strip()
        if text.startswith("file:///"):
            text = text[8:]
            self.url_edit.value = text
        if text and (text.lower().startswith("http://") or text.lower().startswith("https://") or os.path.exists(text)):
            self.convert_btn.disabled = False
        else:
            self.convert_btn.disabled = True
        self.page.update()

    def open_file_dialog(self, e):
        self.file_picker.pick_files(allow_multiple=False, allowed_extensions=["png", "jpg", "jpeg", "svg", "tif", "tiff", "heic", "heif", "ico", "webp", "gif", "bmp"])

    def on_file_picked(self, e):
        if e.files and len(e.files) > 0:
            file_path = e.files[0].path
            try:
                with open(file_path, "rb") as f:
                    self.img_data = f.read()
                self.url_edit.value = file_path
                self.convert_btn.disabled = False
                snack = ft.SnackBar(
                    ft.Text("התמונה נטענה בהצלחה!", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREEN_400,
                    duration=1500
                )
                self.page.open(snack)
            except Exception as ex:
                self.result_text.value = f"שגיאה בטעינת הקובץ: {ex}"
        else:
            self.result_text.value = ""
        self.page.update()

    def convert_image(self, e):
        path = self.url_edit.value.strip().strip('"')
        snack = ft.SnackBar(
            ft.Text("ההמרה בוצעה בהצלחה!", text_align=ft.TextAlign.CENTER),
            bgcolor=ft.Colors.GREEN_400,
            duration=1500
        )
        self.page.open(snack)
        self.result_text.value = ""
        self.html_code = ""
        self.img_data = None

        # קובץ מקומי
        if path and os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    self.img_data = f.read()
            except Exception as ex:
                self.result_text.value = f"שגיאה בטעינת הקובץ: {ex}"
                self.page.update()
                return
        # קישור אינטרנטי
        elif path.lower().startswith("http://") or path.lower().startswith("https://"):
            try:
                with urllib.request.urlopen(path) as resp:
                    self.img_data = resp.read()
            except Exception as ex:
                self.result_text.value = f"שגיאה בטעינת הקישור: {ex}"
                self.page.update()
                return
        else:
            self.result_text.value = "לא נמצאה תמונה להמרה"
            self.page.update()
            return

        # זיהוי סיומת
        file_extension = "png"
        if path:
            ext = os.path.splitext(path)[-1].lstrip(".").lower()
            if ext in ["png", "jpg", "jpeg", "svg", "tif", "tiff", "heic", "heif", "ico", "webp", "gif", "bmp"]:
                file_extension = ext

        encoded = base64.b64encode(self.img_data).decode('utf-8')
        self.html_code = f'<img src="data:image/{file_extension};base64,{encoded}" >'
        self.copy_btn.disabled = False
        self.success_label.visible = True
        self.convert_new_button.visible = True
        self.result_text.value = ""
        self.page.update()

    def copy_to_clipboard(self, e):
        if self.html_code:
            pyperclip.copy(self.html_code)
            snack = ft.SnackBar(
                ft.Text("הטקסט הועתק ללוח, ניתן להדביקו במסמך", text_align=ft.TextAlign.CENTER),
                bgcolor=ft.Colors.GREEN_400,
                duration=1500
            )
            self.page.open(snack)
            self.page.update()

    def reset_for_new_convert(self, e):
        self.img_data = None
        self.html_code = ""
        self.url_edit.value = ""
        self.result_text.value = ""
        self.copy_btn.disabled = True
        self.success_label.visible = False
        snack = ft.SnackBar(
            ft.Text("הטקסט הועתק ללוח, ניתן להדביקו במסמך", text_align=ft.TextAlign.CENTER),
            bgcolor=ft.Colors.GREEN_400,
            duration=1500
        )
        self.page.open(snack)
        self.convert_new_button.visible = False
        self.page.update()

    def get_view(self):
        return self.layout
