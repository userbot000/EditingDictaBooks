#    הוספת מספר עמוד בכותרת הדף
import re
import flet as ft


class AddPageNumberToHeadingToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.replace_option = ft.Dropdown(
            label="בחר את סוג ההחלפה",
            options=[
                ft.dropdown.Option("נקודה ונקודותיים"),
                ft.dropdown.Option('ע"א וע"ב')
            ],
            value="נקודה ונקודותיים",
            width=200
        )

        self.run_button = ft.ElevatedButton("בצע החלפה", on_click=self.run_script)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)

        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            ft.Text(
                "מחליפה כותרת 'דף' + ע\"א/ע\"ב בשורה הבאה ← מוסיפה לכותרת",
                size=14,
                text_align=ft.TextAlign.RIGHT
            ),
            ft.Text(
                "שים לב: התוכנה כבר רצה אוטומטי על 'דף'",
                size=13,
                weight="bold",
                color=ft.Colors.BLUE_900
            ),
            self.replace_option,
            ft.Text("דוגמה: דף ב.  דף ג:  דף ד. | דף ב ע\"א  דף ג ע\"ב", size=13),
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def process_file(self, filename, replace_with, show_message=True):
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.readlines()
        except FileNotFoundError:
            if show_message:
                self.show_custom_message("קלט לא תקין", "הקובץ לא נמצא")
            return
        except UnicodeDecodeError:
            if show_message:
                self.show_custom_message("קלט לא תקין", "קידוד הקובץ אינו נתמך. יש להשתמש בקידוד UTF-8.")
            return
        except Exception as e:
            if show_message:
                self.show_custom_message("קלט לא תקין", f"שגיאה בפתיחת קובץ: {e}")
            return

        changes_made = False
        updated_content = []
        i = 0

        while i < len(content):
            line = content[i]
            match = re.match(r'<h([2-9])>(דף \S+)</h\1>', line)
            if match:
                level = match.group(1)
                title = match.group(2)
                next_line_index = i + 1
                if next_line_index < len(content):
                    next_line = content[next_line_index].strip()
                    pattern = r'(<[a-z]+>)?(ע["\']+?[אב]|עמוד [אב])[.,:()\[\]\'"״׳]?(</[a-z]+>)?\s?'
                    match_next_line = re.match(pattern, next_line)
                    if match_next_line:
                        changes_made = True
                        if replace_with == 'נקודה ונקודותיים':
                            if "א" in match_next_line.group(2):
                                new_title = f'<h{level}>{title.rstrip(".")}.</h{level}>\n'
                            else:
                                new_title = f'<h{level}>{title.rstrip(".")}:</h{level}>\n'
                        elif replace_with == 'ע"א וע"ב':
                            suffix = "ע\"א" if "א" in match_next_line.group(2) else "ע\"ב"
                            new_title = f'<h{level}>{title.rstrip(".")} {suffix}</h{level}>\n'
                        updated_content.append(new_title)
                        modified_next_line = re.sub(pattern, '', next_line, count=1).strip()
                        if modified_next_line != '':
                            updated_content.append(modified_next_line + '\n')
                        i += 1
                    else:
                        updated_content.append(line)
                else:
                    updated_content.append(line)
            else:
                updated_content.append(line)
            i += 1

        if changes_made:
            with open(filename, 'w', encoding='utf-8') as file:
                file.writelines(updated_content)
            if show_message:
                snack = ft.SnackBar(
                    ft.Text("ההחלפה הושלמה בהצלחה!", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREEN_400,
                    duration=1500
                )
                self.page.open(snack)
        else:
            if show_message:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
                    duration=1500
                )
                self.page.open(snack)
        self.page.update()

    def run_script(self, e):
        file_path = self.get_selected_file_name()
        if file_path:
            replace_with = self.replace_option.value
            self.process_file(file_path, replace_with)
        else:
            self.show_custom_message("קלט לא תקין", "נא לבחור קובץ תחילה")
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout
