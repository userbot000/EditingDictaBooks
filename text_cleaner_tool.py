import flet as ft
import re

# תיקון שגיאות נפוצות

class TextCleanerToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        # תיבות סימון
        self.checkboxes = {
            "remove_empty_lines": ft.Checkbox(label="מחיקת שורות ריקות", value=True),
            "remove_double_spaces": ft.Checkbox(label="מחיקת רווחים כפולים", value=True),
            "remove_spaces_before": ft.Checkbox(label="\u202Bמחיקת רווחים לפני - . , : ) ]", value=True),
            "remove_spaces_after": ft.Checkbox(label="\u202Bמחיקת רווחים וירידות שורה אחרי - [ (", value=True),
            "remove_spaces_around_newlines": ft.Checkbox(label="מחיקת רווחים לפני ואחרי אנטר", value=True),
            "replace_double_quotes": ft.Checkbox(label="החלפת 2 גרשים בודדים בגרשיים", value=True),
            "normalize_quotes": ft.Checkbox(label="המרת גרשיים לא סטנדרטיים לגרשיים רגילים", value=True),
        }

        self.run_button = ft.ElevatedButton("הרץ כעת", on_click=self.clean_text)
        self.select_all_button = ft.ElevatedButton("בחר הכל", on_click=self.select_all)
        self.deselect_all_button = ft.OutlinedButton("בטל הכל", on_click=self.deselect_all)
        self.undo_button = ft.OutlinedButton("בטל שינוי אחרון", on_click=self.undo_changes)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.original_text = None

        self.layout = ft.Column([
            ft.Text("תיקון שגיאות נפוצות", size=20, weight="bold", text_align=ft.TextAlign.CENTER),
            ft.Row([self.select_all_button, self.deselect_all_button], spacing=12),
            *self.checkboxes.values(),
            ft.Row([self.run_button, self.undo_button], spacing=12),
            self.result_text
        ], spacing=12)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def clean_text(self, e):
        file_path = self.get_selected_file_name()
        if not file_path:
            self.show_custom_message("קלט לא תקין", "נא לבחור קובץ תחילה")
            return

        if not file_path.lower().endswith('.txt'):
            self.show_custom_message("קלט לא תקין", "סוג הקובץ אינו נתמך\nבחר קובץ טקסט [בסיומת TXT.]")
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
            self.original_text = text

            if self.checkboxes["remove_empty_lines"].value:
                text = re.sub(r'\n\s*\n', '\n', text)
            if self.checkboxes["remove_double_spaces"].value:
                text = re.sub(r' +', ' ', text)
            if self.checkboxes["remove_spaces_before"].value:
                text = re.sub(r'[ \t]+([\)\],.:])', r'\1', text)
            if self.checkboxes["remove_spaces_after"].value:
                text = re.sub(r'(\s|^)([\[\(])(\s+)', r'\1\2', text, flags=re.MULTILINE)
            if self.checkboxes["remove_spaces_around_newlines"].value:
                text = re.sub(r'\s*\n\s*', '\n', text)
            if self.checkboxes["replace_double_quotes"].value:
                text = text.replace("''", '"').replace("``", '"').replace("’’", '"').replace("׳׳", '"').replace("‘‘", '"')
            if self.checkboxes["normalize_quotes"].value:
                text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'").replace("„", '"').replace("׳", "'").replace("`", "'")

            text = text.rstrip()

            if text == self.original_text:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
                    duration=1500
                )
                self.page.open(snack)
            else:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(text)
                snack = ft.SnackBar(
                    ft.Text("השינויים בוצעו בהצלחה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREEN_400,
                    duration=1500
                )
                self.page.open(snack)
            self.page.update()

        except FileNotFoundError:
            self.show_custom_message("קלט לא תקין", "הקובץ לא נמצא")
        except UnicodeDecodeError:
            self.show_custom_message("קלט לא תקין", "קידוד הקובץ אינו נתמך. יש להשתמש בקידוד UTF-8.")
        except Exception as e:
            self.show_custom_message("שגיאה", f"שגיאה בעיבוד הקובץ: {str(e)}")

    def select_all(self, e):
        for cb in self.checkboxes.values():
            cb.value = True
        self.page.update()

    def deselect_all(self, e):
        for cb in self.checkboxes.values():
            cb.value = False
        self.page.update()

    def undo_changes(self, e):
        file_path = self.get_selected_file_name()
        if file_path and self.original_text is not None:
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(self.original_text)
            snack = ft.SnackBar(
                ft.Text("הקובץ שוחזר למצבו הקודם", text_align=ft.TextAlign.CENTER),
                bgcolor=ft.Colors.GREEN_400,
                duration=1500
            )
            self.page.open(snack)
            self.page.update()
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout
