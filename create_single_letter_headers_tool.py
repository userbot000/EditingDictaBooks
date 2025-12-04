# יצירת כותרות לאותיות

import flet as ft


class CreateSingleLetterHeadersToolFlet:
    def __init__(self, page, gematria, get_selected_file_name,refresh_view=None):
        self.page = page
        self.gematria = gematria
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.start_var = ft.Dropdown(
            label="תו בתחילת האות",
            options=[ft.dropdown.Option(x) for x in ["", "(", "["]],
            value="",
            width=130
        )
        self.end_var = ft.Dropdown(
            label="תו/ים בסוף האות",
            options=[ft.dropdown.Option(x) for x in [
                '', '.', ',', "'", "',", "'.", ']', ')', "']", "')", "].",
                ").", "],", "),", "'),", "').", "'],", "']."]],
            value='',
            width=130
        )
        self.bold_var = ft.Checkbox(label="לחפש אותיות מודגשות בלבד", value=True)
        self.level_var = ft.Dropdown(
            label="רמת כותרת",
            options=[ft.dropdown.Option(str(i)) for i in range(2, 7)],
            value="3",
            width=100
        )
        self.ignore_entry = ft.TextField(
            label="התעלם מהתווים הבאים",
            value='<big> </big> <i> </i> </small> </small> <span> </span> <br> </br> <p> </p>',
            width=350
        )
        self.remove_entry = ft.TextField(
            label="הסר את התווים הבאים מהכותרות שיווצרו",
            value=', : " \' . ( ) [ ] { }',
            width=350
        )
        self.max_sign_var = ft.Dropdown(
            label="מספר כותרת מקסימלית",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 1000)],
            value="999",
            width=100
        )
        self.run_button = ft.ElevatedButton("הפעל", on_click=self.run_script)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)

        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            ft.Row([self.start_var, self.end_var], spacing=12),
            self.bold_var,  # בשורה חדשה
            ft.Row([self.level_var, self.max_sign_var], spacing=12),
            self.ignore_entry,
            self.remove_entry,
            ft.Text("מומלץ מאוד ליצור גיבוי של הספר לפני הפעלת תוכנה זו!!", size=16, weight="bold", color=ft.Colors.RED_700),
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def strip_html_tags(self, text, ignore=None):
        if ignore is None:
            ignore = []
        for tag in ignore:
            text = text.replace(tag, "")
        return text

    def ot(self, text, end):
        remove = ["<b>", "</b>", "<big>", "</big>", "<i>", "</i>", "</small>", "</small>", "<span>", "</span>", "<br>", "</br>", "<p>", "</p>", ":", '"', ",", ";", "[", "]", "(", ")", "{", "}", "'", ".", "״", '"', "'"]
        aa = ["ק", "ר", "ש", "ת", "תק", "תר", "תש", "תת", "תתק", "יה", "יו", "קיה", "קיו", "ריה", "ריו", "שיה", "שיו", "תיה", "תיו", "תקיה", "תקיו", "תריה", "תריו", "תשיה", "תשיו", "תתיה", "תתיו", "תתקיה", "תתקיו"]
        bb = ["ם", "ן", "ץ", "ף", "ך"]
        cc = ["ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי", "ששי", "שביעי", "שמיני", "תשיעי", "עשירי", "חי", "יוד", "למד", "נון", "טל", "דש", "שדמ", "ער", "שדם", "תשדם", "תשדמ", "ערה", "ערב", "עדר", "רחצ"]
        append_list = []
        for i in aa:
            for ot_sofit in bb:
                append_list.append(i + ot_sofit)
        for tage in remove:
            text = text.replace(tage, "")
        withaute_gershayim = [self.gematria.to_hebrew(i) for i in range(1, end)] + bb + cc + append_list + aa
        return text in withaute_gershayim

    def main(self, book_file, finde, end, level_num, ignore, start, remove):
        with open(book_file, "r", encoding="utf-8") as file_input:
            content = file_input.read().splitlines()
            all_lines = content[0:1]
            for line in content[1:]:
                words = line.split()
                try:
                    if self.strip_html_tags(words[0], ignore).endswith(finde) and self.ot(words[0], end) and self.strip_html_tags(words[0], ignore).startswith(start):
                        heading_line = f"<h{level_num}>{self.strip_html_tags(words[0], remove)}</h{level_num}>"
                        all_lines.append(heading_line)
                        if words[1:]:
                            fix_2 = " ".join(words[1:])
                            all_lines.append(fix_2)
                    else:
                        all_lines.append(line)
                except IndexError:
                    all_lines.append(line)
        join_lines = "\n".join(all_lines)
        with open(book_file, "w", encoding="utf-8") as autpoot:
            autpoot.write(join_lines)

    def run_script(self, e):
        book_file = self.get_selected_file_name()
        finde = self.end_var.value
        remove = ["<b>", "</b>", "<big>", "</big>", "<i>", "</i>", "</small>", "</small>", "<span>", "</span>", "<br>", "</br>", "<p>", "</p>"] + self.remove_entry.value.split()
        ignore = self.ignore_entry.value.split()
        start = self.start_var.value
        is_bold_checked = self.bold_var.value

        if is_bold_checked:
            finde += "</b>"
            start = "<b>" + start
        else:
            ignore += ["<b>", "</b>"]

        try:
            end = int(self.max_sign_var.value)
            level_num = int(self.level_var.value)
        except ValueError:
            self.show_custom_message("קלט לא תקין", "אנא הזן 'מספר כותרת מקסימלית' ו'רמת כותרת' תקינים")
            return

        if not book_file:
            self.show_custom_message("קלט לא תקין", "אנא בחר קובץ")
            return

        try:
            self.main(book_file, finde, end + 1, level_num, ignore, start, remove)
            snack = ft.SnackBar(
                ft.Text("התוכנה רצה בהצלחה!", text_align=ft.TextAlign.CENTER),
                bgcolor=ft.Colors.GREEN_400,
                duration=1500
            )
            self.page.open(snack)
        except Exception as e:
            self.result_text.value = f"שגיאה: {e}"
        self.page.update()
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout
