# ניקוד ודגשים   

import flet as ft
import re


class EmphasizeAndPunctuateToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.ending_var = ft.Dropdown(
            label="בחר פעולה לסוף קטע",
            options=[
                ft.dropdown.Option("הוסף נקודותיים"),
                ft.dropdown.Option("הוסף נקודה"),
                ft.dropdown.Option("ללא שינוי"),
            ],
            value="הוסף נקודותיים",
            width=170
        )
        self.emphasize_var = ft.Checkbox(label="הדגש את תחילת הקטעים", value=True)
        self.word_count_label = ft.Text(
            "התוכנה פועלת רק על שורות שיש בהם עשר מילים ומעלה",
            size=16,
            weight="bold",
            text_align=ft.TextAlign.CENTER
        )
        self.run_button = ft.ElevatedButton("הפעל", on_click=self.run_processing)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            self.ending_var,
            self.emphasize_var,
            self.word_count_label,
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def process_file(self, file_path, add_ending, emphasize_start):
        import re
        if not file_path or not file_path.lower().endswith('.txt'):
            self.show_custom_message("קלט לא תקין", "סוג הקובץ אינו נתמך\nבחר קובץ טקסט [בסיומת TXT.]")
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            changed = False
            for i in range(len(lines)):
                line = lines[i].rstrip('\n')
                words = line.split()

                # בדיקה אם יש יותר מעשר מילים ושאין סימן כותרת בהתחלה
                if len(words) > 10 and not any(line.startswith(f'<h{n}>') for n in range(2, 10)):
                    # הוספת סימן בסוף השורה
                    if add_ending != "ללא שינוי":
                        if line.endswith(','):
                            line = line.rstrip(', ')
                            if add_ending == "הוסף נקודה":
                                line += '.'
                            elif add_ending == "הוסף נקודותיים":
                                line += ':'
                            changed = True
                        elif not line.endswith(('.', ':', '!', '?')) and not any(line.endswith(tag) for tag in ['</small>', '</big>', '</b>']):
                            if add_ending == "הוסף נקודה":
                                line += '.'
                            elif add_ending == "הוסף נקודותיים":
                                line += ':'
                            changed = True

                    # הדגשת המילה הראשונה אם אין סימנים מיוחדים
                    if emphasize_start:
                        first_word = words[0]
                        if not any(tag in first_word for tag in ['<b>', '<small>', '<big>', '<h2>', '<h3>', '<h4>', '<h5>', '<h6>']):
                            if not (first_word.startswith('<') and first_word.endswith('>')):
                                line = '<b>' + first_word + '</b> ' + ' '.join(words[1:])
                                changed = True

                    lines[i] = line + '\n'

            if changed:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.writelines(lines)
                snack = ft.SnackBar(
                    ft.Text("השינויים נשמרו בהצלחה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREEN_400,
                    duration=1500
                )
                self.page.open(snack)
            else:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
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

    def run_processing(self, e):
        file_path = self.get_selected_file_name()
        if file_path:
            add_ending = self.ending_var.value
            emphasize_start = self.emphasize_var.value
            self.process_file(file_path, add_ending, emphasize_start)
        else:
            self.show_custom_message("קלט לא תקין", "אנא בחר קובץ תחילה")
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout
