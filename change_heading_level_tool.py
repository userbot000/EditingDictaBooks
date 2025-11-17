# שינוי רמת כותרת    
import re
import flet as ft


class ChangeHeadingLevelToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.current_level_var = ft.Dropdown(
            label="רמת כותרת נוכחית",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 10)],
            value="2",
            width=100
        )
        self.new_level_var = ft.Dropdown(
            label="רמת כותרת חדשה",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 10)],
            value="3",
            width=100
        )
        self.run_button = ft.ElevatedButton("שנה רמת כותרת", on_click=self.run_script)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            ft.Row([self.current_level_var, self.new_level_var], spacing=16),
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def change_heading_level_func(self, file_path, current_level, new_level):
        if not file_path:
            self.show_custom_message("קלט לא תקין", "נא לבחור קובץ תחילה")
            return
        if not file_path.lower().endswith('.txt'):
            self.show_custom_message("קלט לא תקין", "סוג הקובץ אינו נתמך\nבחר קובץ טקסט [בסיומת TXT.]")
            return
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()

            current_tag = f"h{current_level}"
            new_tag = f"h{new_level}"
            updated_content = re.sub(
                f"<{current_tag}>(.*?)</{current_tag}>",
                f"<{new_tag}>\\1</{new_tag}>",
                content,
                flags=re.DOTALL
            )

            if content == updated_content:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
                    duration=1500
                )
                self.page.open(snack)
                self.page.update()
                return
            else:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(updated_content)
                snack = ft.SnackBar(
                    ft.Text("רמות הכותרות עודכנו בהצלחה!", text_align=ft.TextAlign.CENTER),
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
            self.show_custom_message("שגיאה", f"ארעה שגיאה במהלך העיבוד: {str(e)}")

    def run_script(self, e):
        file_path = self.get_selected_file_name()
        current_level = self.current_level_var.value
        new_level = self.new_level_var.value

        if not current_level.isdigit() or not new_level.isdigit():
            self.show_custom_message("קלט לא תקין", "אנא הכנס רמות מספריות חוקיות")
            return

        self.change_heading_level_func(file_path, current_level, new_level)
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout
