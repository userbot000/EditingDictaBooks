import flet as ft
import os
import requests

# סנכרון דיקטה

class DictaSyncToolFlet:
    def __init__(self, page, _, refresh_view=None):
        self.page = page
        self.folder_path = None
        self.refresh_view = refresh_view

        self.folder_picker = ft.FilePicker(on_result=self.on_folder_picked)
        page.overlay.append(self.folder_picker)

        self.pick_folder_btn = ft.ElevatedButton(
            "בחר תיקיית ספרים",
            icon=ft.Icons.FOLDER_OPEN,
            on_click=self.pick_folder
        )
        self.sync_btn = ft.ElevatedButton(
            "סנכרן ספרים",
            icon=ft.Icons.SYNC,
            on_click=self.sync_books,
            disabled=True
        )
        self.log_box = ft.TextField(
            label="לוג פעולות",
            multiline=True,
            min_lines=10,
            max_lines=13,
            read_only=True,
            width=380
        )

        self.layout = ft.Column([
            ft.Text("סנכרון ספרי דיקטה מאתר אוצריא", size=18, weight="bold"),
            self.pick_folder_btn,
            self.sync_btn,
            self.log_box
        ], spacing=16)

    def pick_folder(self, e):
        self.folder_picker.get_directory_path()

    def on_folder_picked(self, e):
        if e.path:
            self.folder_path = e.path
            self.log_box.value += f"\nנבחרה תיקייה: {self.folder_path}"
            self.sync_btn.disabled = False
            self.page.update()

    def sync_books(self, e):
        folder = self.folder_path
        if not folder:
            self.log_box.value += "\nיש לבחור תיקייה תחילה"
            self.page.update()
            return

        BASE_URL = "https://raw.githubusercontent.com/zevisvei/otzaria-library/refs/heads/main/"
        try:
            # קבלת רשימת קבצים מ-GitHub
            resp = requests.get(BASE_URL + "DictaToOtzaria/ספרים/לא ערוך/list.txt", verify=False)
            if resp.status_code != 200:
                self.log_box.value += f"\nשגיאה בקבלת רשימת קבצים: {resp.status_code}"
                self.page.update()
                return
            list_from_github = resp.text.splitlines()
            self.log_box.value += f"\nנמצאו {len(list_from_github)} קבצים בשרת"

            # קבלת קבצים מקומיים
            local_files = []
            for root, _, files in os.walk(folder):
                for file in files:
                    if file.endswith(".txt"):
                        rel_path = os.path.relpath(os.path.join(root, file), folder)
                        local_files.append(rel_path)

            # הורדת קבצים חסרים
            files_to_download = [f for f in list_from_github if f.replace("/", os.sep) not in local_files]
            for file in files_to_download:
                file_path = os.path.join(folder, file.replace("/", os.sep))
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                url = BASE_URL + f"DictaToOtzaria/ספרים/לא ערוך/אוצריא/{file}"
                r = requests.get(url, verify=False)
                if r.status_code == 200:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(r.text)
                    self.log_box.value += f"\nהורד: {file}"
                else:
                    self.log_box.value += f"\nשגיאה בהורדה: {file}"
                self.page.update()

            # מחיקת קבצים שאינם בשרת
            files_to_delete = [f for f in local_files if f not in [x.replace("/", os.sep) for x in list_from_github]]
            for file in files_to_delete:
                file_path = os.path.join(folder, file)
                try:
                    os.remove(file_path)
                    self.log_box.value += f"\nנמחק: {file}"
                except Exception as ex:
                    self.log_box.value += f"\nשגיאה במחיקה: {file} ({ex})"
                self.page.update()

            self.log_box.value += "\nהסנכרון הושלם!"
            self.page.update()
        except Exception as ex:
            self.log_box.value += f"\nשגיאה: {ex}"
            self.page.update()

    def get_view(self):
        return self.layout
