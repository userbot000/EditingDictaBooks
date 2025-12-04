# pip install flet gematriapy pyperclip requests beautifulsoup4
import flet as ft
import os
from bs4 import BeautifulSoup
import re
import gematriapy
import pyperclip
import requests
# גרסת התוכנה - משתנה גלובלי מרכזי
VERSION = "3.8.0"

# יצירת כותרות לאוצריא

class CreateHeadersToolFlet:
    def __init__(self, page, gematria, AddPageNumberToHeading, get_selected_file_name,refresh_view=None):
        self.page = page
        self.gematria = gematria
        self.AddPageNumberToHeading = AddPageNumberToHeading
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        search_choices = ["דף", "עמוד", "פרק", "פסוק", "שאלה", "סימן", "סעיף", "הלכה", "הלכות", "סק", "ענף"]
        self.level_dropdown = ft.Dropdown(
            label="בחר מילה",
            options=[ft.dropdown.Option(x) for x in search_choices],
            value=search_choices[0],
            width=130
        )
        self.level_textfield = ft.TextField(
            label="או כתוב מילה ידנית",
            value="",
            width=130
        )
        self.end_var = ft.Dropdown(
            label="מספר כותרת מקסימלית",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 1000)],
            value="999",
            width=130
        )
        self.heading_level_var = ft.Dropdown(
            label="רמת כותרת",
            options=[ft.dropdown.Option(str(i)) for i in range(2, 7)],
            value="2",
            width=130
        )
        self.explanation = ft.Text(
            "בתיבת 'מילה לחפש' יש לבחור או להקליד את המילה בה אנו רוצים שתתחיל הכותרת.\n"
            "לדוג': פרק/פסוק/סימן/סעיף/הלכה/שאלה/עמוד/סק/ענף\n\n"
            "שים לב!\nאין להקליד רווח אחרי המילה, וכן אין להקליד את התו גרש (') או גרשיים (\"), וכן אין להקליד יותר ממילה אחת",
            size=16,
            text_align=ft.TextAlign.RIGHT
        )
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.run_button = ft.ElevatedButton("הפעל", on_click=self.run_script)

        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            ft.Row([self.level_dropdown, self.level_textfield], spacing=12),
            self.end_var,
            self.heading_level_var,
            self.explanation,
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message_parts):
        full_message = ""
        for part in message_parts:
            full_message += f"{part[0]}\n"
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(full_message)
        self.page.open(self.dialog)
        self.page.update()

    def ot(self, text, end):
        remove = ["<b>", "</b>", "<big>", "</big>", ":", '"', ",", ";", "[", "]", "(", ")", "'", ".", "״", "‚", "”", "’"]
        aa = ["ק", "ר", "ש", "ת", "תק", "תר", "תש", "תת", "תתק", "יה", "יו", "קיה", "קיו", "ריה", "ריו", "שיה", "שיו", "תיה", "תיו", "תקיה", "תקיו", "תריה", "תריו", "תשיה", "תשיו", "תתיה", "תתיו", "תתקיה", "תתקיו"]
        bb = ["ם", "ן", "ץ", "ף", "ך"]
        cc = ["ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי", "ששי", "שביעי", "שמיני", "תשיעי", "עשירי", "יוד", "למד", "נון", "דש", "חי", "טל", "שדמ", "ער", "שדם", "תשדם", "תשדמ", "ערב", "ערה", "עדר", "רחצ"]
        append_list = []
        for i in aa:
            for ot_sofit in bb:
                append_list.append(i + ot_sofit)

        for tage in remove:
            text = text.replace(tage, "")
        withaute_gershayim = [self.gematria.to_hebrew(i) for i in range(1, end)] + bb + cc + append_list + aa
        return text in withaute_gershayim

    def strip_html_tags(self, text):
        html_tags = ["<b>", "</b>", "<big>", "</big>", ":", '"', ",", ";", "[", "]", "(", ")", "'", "״", ".", "‚", "”", "’"]
        for tag in html_tags:
            text = text.replace(tag, "")
        return text

    def main(self, book_file, finde, end, level_num):
        found = False
        count_headings = 0
        finde_cleaned = self.strip_html_tags(finde).strip()
        with open(book_file, "r", encoding="utf-8") as file_input:
            content = file_input.read().splitlines()
            all_lines = content[0:2]
            i = 2
            while i < len(content):
                line = content[i]
                words = line.split()
                try:
                    if len(words) >= 2 and self.strip_html_tags(words[0]) == finde_cleaned and self.ot(self.strip_html_tags(words[1]), end):
                        found = True
                        count_headings += 1
                        heading_line = f"<h{level_num}>{self.strip_html_tags(words[0])} {self.strip_html_tags(words[1])}</h{level_num}>"
                        all_lines.append(heading_line)
                        if words[2:]:
                            fix_2 = " ".join(words[2:])
                            all_lines.append(fix_2)
                    elif (len(words) == 1 and self.strip_html_tags(words[0]) == finde_cleaned and i + 1 < len(content)):
                        next_line = content[i + 1]
                        next_words = next_line.split()
                        if (len(next_words) >= 1 and self.ot(self.strip_html_tags(next_words[0]), end)):
                            found = True
                            count_headings += 1
                            heading_line = f"<h{level_num}>{self.strip_html_tags(words[0])} {self.strip_html_tags(next_words[0])}</h{level_num}>"
                            all_lines.append(heading_line)
                            if next_words[1:]:
                                fix_2 = " ".join(next_words[1:])
                                all_lines.append(fix_2)
                            i += 1
                        else:
                            all_lines.append(line)
                    else:
                        all_lines.append(line)
                except IndexError:
                    all_lines.append(line)
                i += 1
        join_lines = "\n".join(all_lines)
        with open(book_file, "w", encoding="utf-8") as autpoot:
            autpoot.write(join_lines)

        return found, count_headings

    def run_script(self, e):
        print ("play")
        book_file = self.get_selected_file_name()
        finde = self.level_textfield.value.strip() if self.level_textfield.value.strip() else self.level_dropdown.value
        print(f"[DEBUG] book_file: {book_file}")
        print(f"[DEBUG] finde: {finde}")
        try:
            end = int(self.end_var.value)
            level_num = int(self.heading_level_var.value)
            print(f"[DEBUG] end: {end}")
            print(f"[DEBUG] level_num: {level_num}")
        except ValueError:
            print("[DEBUG] ValueError: end or level_num not valid")
            self.show_custom_message(
                "קלט לא תקין",
                [("אנא הזן 'מספר כותרת מקסימלית' ו'רמת כותרת' תקינים", 12)]
            )
            return

        if not book_file or not finde:
            print("[DEBUG] book_file or finde missing")
            self.show_custom_message(
                "קלט לא תקין",
                [("אנא מלא את כל השדות", 12)]
            )
            return

        try:
            print("[DEBUG] Calling main...")
            found, count_headings = self.main(book_file, finde, end + 1, level_num)
            print(f"[DEBUG] main returned: found={found}, count_headings={count_headings}")
            if found and count_headings > 0:
                detailed_message = [
                    ("התוכנה רצה בהצלחה!", 12),
                    (f"נוצרו {count_headings} כותרות", 15, "bold"),
                    ("כעת פתח את הספר בתוכנת 'אוצריא', והשינויים ישתקפו ב'ניווט' שבתפריט הצידי.", 11),
                    ("אם ישנם טעויות או תיקונים, פתח את הספר בעורך טקסט, כגון פנקס רשימות, וורד, notepad או vs code, ותקן את הדרוש תיקון", 11),
                    ("שים לב! אם הספר כבר פתוח ב'אוצריא', יש לסגור אותו ולפתוח אותו שוב, אך אין צורך להפעיל את התוכנה מחדש", 9),
                ]
                if finde == "דף":
                    print("[DEBUG] Adding page numbers...")
                    add_page_number = self.AddPageNumberToHeading()
                    add_page_number.process_file(book_file, "נקודה ונקודותיים", show_message=False)
                    detailed_message.insert(2, ("בנוסף, הוכנסו מספרי העמודים לכותרות הדף כנקודה ונקודותיים", 11, "bold"))
                self.show_custom_message("!מזל טוב", detailed_message)
            else:
                print("[DEBUG] No headings found to replace.")
                self.show_custom_message("!שים לב", [("לא נמצא מה להחליף", 12)])
        except Exception as e:
            print(f"[DEBUG] Exception: {e}")
            self.show_custom_message("שגיאה", [("אירעה שגיאה: " + str(e), 12)])
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout

# יצירת כותרות לאותיות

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
        remove = ["<b>", "</b>", "<big>", "</big>", "<i>", "</i>", "</small>", "</small>", "<span>", "</span>", "<br>", "</br>", "<p>", "</p>", ":", '"', ",", ";", "[", "]", "(", ")", "{", "}", "'", ".", "״", "”", "’"]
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


#    הוספת מספר עמוד בכותרת הדף
import re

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
                "התוכנה מחליפה בקובץ בכל מקום שיש כותרת 'דף' ובתחילת שורה הבאה כתוב: ע\"א או ע\"ב, כגון:\n"
                "<h2>דף ב</h2>\nע\"א [טקסט כלשהו]\n"
                "הפעלת התוכנה תעדכן את הכותרת ל:\n"
                "<h2>דף ב.</h2>\n[טקסט כלשהו]",
                size=16,
                text_align=ft.TextAlign.RIGHT
            ),
            ft.Text(
                "שים לב, התוכנה כבר רצה באופן אוטומטי בהרצת התוכנה הראשית על המילה 'דף'",
                size=14,
                weight="bold",
                color=ft.Colors.BLUE_900
            ),
            self.replace_option,
            ft.Text("לדוגמה: דף ב.   דף ב:   דף ג.   דף ג: דף ד. דף ד:וכן הלאה", size=14),
            ft.Text("או: דף ב ע\" א   דף ב ע\"ב   דף ג ע\"א   דף ג ע\"בוכן הלאה", size=14),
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

# שינוי רמת כותרת    
import re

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

 # ניקוד ודגשים   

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

# יצירת כותרת עמוד ב
import re

class CreatePageBHeadersToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.explanation = ft.Text(
            "התוכנה יוצרת כותרת בכל מקום בקובץ שכתוב בתחילת שורה -\n"
            "'עמוד ב', או 'ע\"ב'.\n"
            "באם כתוב את המילה 'שם' לפני המילים הנ\"ל, המילה 'שם' נמחקת\n"
            "ובאם כתוב את המילה 'גמרא' לפני המילים 'עמוד ב' או 'ע\"ב'\n"
            "התוכנה תעביר את המילה 'גמרא' לתחילת השורה שאחרי הכותרת",
            size=16,
            text_align=ft.TextAlign.CENTER
        )
        self.header_var = ft.Dropdown(
            label="בחר רמת כותרת",
            options=[ft.dropdown.Option(str(i)) for i in range(2, 7)],
            value="3",
            width=100
        )
        self.run_button = ft.ElevatedButton("הפעל", on_click=self.run_script)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            self.explanation,
            self.header_var,
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def build_tag_agnostic_pattern(self, word, optional_end_chars="['\"’]*"):
        ANY_TAGS_SPACES = r'(?:<[^>]+>\s*)*'
        pattern = ''
        for char in word:
            pattern += ANY_TAGS_SPACES + re.escape(char)
        pattern += ANY_TAGS_SPACES
        if optional_end_chars:
            pattern += optional_end_chars + ANY_TAGS_SPACES
        return pattern

    def strip_and_replace(self, text, header_level, counter):
        ANY_TAGS_SPACES = r'(?:<[^>]+>\s*)*'
        NON_WORD = r'(?:[^\w<>]|$)'
        pattern = r"^\s*" + ANY_TAGS_SPACES

        # אופציונלי: המילה 'שם'
        shem_pattern = self.build_tag_agnostic_pattern('שם', optional_end_chars='')
        pattern += r"(?P<shem>" + shem_pattern + r"\s*)?"

        # אופציונלי: 'גמרא' וגרסאותיה
        gmarah_variants = ['גמרא', 'בגמרא', "גמ'", "בגמ'"]
        gmarah_patterns = [self.build_tag_agnostic_pattern(word, optional_end_chars='') for word in gmarah_variants]
        gmarah_pattern = r"(?P<gmarah>" + '|'.join(gmarah_patterns) + r")\s*"
        pattern += r"(?:" + gmarah_pattern + ")?"

        # 'עמוד ב' או 'ע\"ב'
        ab_variants = ['עמוד ב', 'ע"ב', "ע''ב", "ע'ב"]
        ab_patterns = [r"(?<!\w)" + self.build_tag_agnostic_pattern(word) + r"(?!\w)" for word in ab_variants]
        ab_pattern = r"(?P<ab>" + '|'.join(ab_patterns) + r")"

        pattern += ab_pattern
        pattern += NON_WORD
        pattern += r"(?P<rest>.*)"

        match_pattern = re.compile(pattern, re.IGNORECASE | re.UNICODE)

        def replace_function(match):
            header = f"<h{header_level}>עמוד ב</h{header_level}>"
            rest_of_line = match.group('rest').lstrip()
            gmarah_text = match.group('gmarah')
            if gmarah_text:
                gmarah_text = re.sub(ANY_TAGS_SPACES, '', gmarah_text).strip()
            counter[0] += 1
            if gmarah_text:
                return f"{header}\n{gmarah_text} {rest_of_line}\n" if rest_of_line else f"{header}\n{gmarah_text}\n"
            else:
                return f"{header}\n{rest_of_line}\n" if rest_of_line else f"{header}\n"

        # אם כבר יש תג כותרת, לא משנים
        if re.search(r"<h\d>.*?</h\d>", text, re.IGNORECASE):
            return text

        new_text = match_pattern.sub(replace_function, text)
        new_text = re.sub(r'\n\s*\n', '\n', new_text)
        return new_text

    def process_file(self, file_path, header_level):
        if not file_path or not file_path.lower().endswith('.txt'):
            self.show_custom_message("קלט לא תקין", "סוג הקובץ אינו נתמך\nבחר קובץ טקסט [בסיומת TXT.]")
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            new_lines = []
            counter = [0]

            for line in lines:
                new_line = self.strip_and_replace(line, header_level, counter)
                new_lines.append(new_line)

            with open(file_path, 'w', encoding='utf-8') as file:
                file.writelines(new_lines)

            if counter[0] == 0:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
                    duration=1500
                )
                self.page.open(snack)
            else:
                snack = ft.SnackBar(
                    ft.Text(f"נוספו {counter[0]} כותרות לקובץ!", text_align=ft.TextAlign.CENTER),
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
            self.show_custom_message("שגיאה", f"שגיאה בפתיחת קובץ: {e}")

    def run_script(self, e):
        file_path = self.get_selected_file_name()
        try:
            header_level = int(self.header_var.value)
        except ValueError:
            self.show_custom_message("שגיאה", "רמת הכותרת צריכה להיות מספר בין 2 ל-6")
            return

        if not file_path:
            self.show_custom_message("קלט לא תקין", "נא לבחור קובץ תחילה")
            return

        if header_level < 2 or header_level > 6:
            self.show_custom_message("שגיאה", "בחר רמת כותרת בין 2 ל-6")
            return

        self.process_file(file_path, header_level)
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout


# החלפת כותרות עמוד ב
class ReplacePageBHeadersToolFlet:
    def __init__(self, page, get_selected_file_name,refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.explanation = ft.Text(
            "שים לב!\nהתוכנה פועלת רק אם הדפים והעמודים הוגדרו כבר ככותרות\n[לא משנה באיזה רמת כותרת]\nכגון:  <h3>עמוד ב</h3> או: <h2>עמוד ב</h2> וכן הלאה\n\n"
            "זהירות!\nבדוק היטב שלא פספסת שום כותרת של 'דף' לפני שאתה מריץ תוכנה זו\n"
            "כי במקרה של פספוס, הכותרת 'עמוד ב' שאחרי הפספוס תהפך לכותרת שגויה\n",
            size=12,
            text_align=ft.TextAlign.CENTER
        )
        self.replace_type = ft.Dropdown(
            label="בחר את סוג ההחלפה",
            options=[
                ft.dropdown.Option("נקודותיים"),
                ft.dropdown.Option('ע"ב')
            ],
            value="נקודותיים",
            width=160
        )
        self.example1 = ft.Text("לדוגמא:\nדף ב:   דף ג:   דף ד:   דף ה:\nוכן הלאה", size=12, text_align=ft.TextAlign.CENTER)
        self.example2 = ft.Text("או:\nדף ב ע\"ב   דף ג ע\"ב   דף ד ע\"ב   דף ה ע\"ב\nוכן הלאה", size=12, text_align=ft.TextAlign.CENTER)
        self.run_button = ft.ElevatedButton("בצע החלפה", on_click=self.run_script)
        self.result_text = ft.Text("", size=16, color=ft.Colors.GREEN_800)
        self.dialog = ft.AlertDialog(title=ft.Text(""), content=ft.Text(""))

        self.layout = ft.Column([
            self.explanation,
            self.replace_type,
            self.example1,
            self.example2,
            self.run_button,
            self.result_text
        ], spacing=16)

    def show_custom_message(self, title, message):
        self.dialog.title = ft.Text(title)
        self.dialog.content = ft.Text(message)
        self.page.open(self.dialog)
        self.page.update()

    def update_file(self, file_path, replace_type):
        import re
        if not file_path or not file_path.lower().endswith('.txt'):
            self.show_custom_message("קלט לא תקין", "סוג הקובץ אינו נתמך\nבחר קובץ טקסט [בסיומת TXT.]")
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()

            previous_title = ""
            previous_level = ""
            replacements_made = 0

            def replace_match(match):
                nonlocal previous_title, previous_level, replacements_made
                level = match.group(1)
                title = match.group(2)

                # בדיקה אם הכותרת היא "דף"
                if re.match(r"דף \S+\.?", title):
                    previous_title = title.strip()
                    previous_level = level
                    return match.group(0)

                # בדיקה אם הכותרת היא "עמוד ב"
                elif title == "עמוד ב":
                    replacements_made += 1
                    if replace_type == "נקודותיים":
                        return f'<h{previous_level}>{previous_title.rstrip(".")}:</h{previous_level}>'
                    elif replace_type == "ע\"ב":
                        modified_title = re.sub(r'( ע\"א| עמוד א)$', '', previous_title)
                        return f'<h{previous_level}>{modified_title.rstrip(".")} ע\"ב</h{previous_level}>'

                return match.group(0)

            content = re.sub(r'<h([1-9])>(.*?)</h\1>', replace_match, content)

            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)

            if replacements_made == 0:
                snack = ft.SnackBar(
                    ft.Text("אין מה להחליף בקובץ זה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.GREY_400,
                    duration=1500
                )
                self.page.open(snack)
            else:
                snack = ft.SnackBar(
                    ft.Text(f"הקובץ עודכן בהצלחה!\nבוצעו {replacements_made} החלפות", text_align=ft.TextAlign.CENTER),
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
            self.show_custom_message("קלט לא תקין", f"שגיאה בפתיחת קובץ: {e}")

    def run_script(self, e):
        file_path = self.get_selected_file_name()
        replace_type = self.replace_type.value
        self.update_file(file_path, replace_type)
        if self.refresh_view:
            self.refresh_view()

    def get_view(self):
        return self.layout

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
            ft.Row([self.run_button, self.undo_button], spacing=12),  # כפתורים אחד ליד השני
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
                text = text.replace("''", '"').replace("``", '"').replace("’’", '"')
            if self.checkboxes["normalize_quotes"].value:
                text = text.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'").replace("„", '"')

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

    def get_view(self):
        return self.layout


#   בדיקת שגיאות בכותרות רגילות ועל הש"ס

class HeaderErrorCheckerFlet:
    def __init__(self, page, get_selected_file_name, refresh_view=None):
        self.page = page
        self.get_selected_file_name = get_selected_file_name
        self.refresh_view = refresh_view

        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(
                    text="בדיקת שגיאות רגילה",
                    content=self.create_regular_tab()
                ),
                ft.Tab(
                    text="בדיקת שגיאות לש״ס",
                    content=self.create_shas_tab()
                ),
            ],
            expand=True
        )

        self.layout = ft.Container(
            content=ft.Column([self.tabs], expand=True),
            expand=True,
            bgcolor=ft.Colors.PINK_50,
            padding=ft.Padding(0, 0, 0, 0),
            border_radius=12
        )

    def create_regular_tab(self):
        self.re_start_entry = ft.TextField(
            label="תו/ים בתחילת הכותרת",
            value='\u200F',
            width=160,
            text_align=ft.TextAlign.RIGHT
        )
        self.re_end_entry = ft.TextField(
            label="תו/ים בסוף הכותרת",
            value='\u200F',
            width=160,
            text_align=ft.TextAlign.RIGHT
        )
        self.gershayim_var = ft.Checkbox(
            label="הגדר גרש/ים כתקינים",
            value=False
        )
        self.missing_levels_label = ft.Text(
            size=14,
            color=ft.Colors.BLUE,
            visible=False
        )
        self.regular_textboxes = self.create_textboxes()
        return ft.Container(
            content=ft.Column([
                ft.Container(height=16),
                ft.Row([
                    self.re_start_entry,
                    self.re_end_entry,
                    self.gershayim_var,
                    ft.ElevatedButton("בדוק שגיאות", on_click=self.run_regular_check)
                ], spacing=8),
                ft.Container(
                    content=self.create_two_column_layout(self.regular_textboxes),
                    expand=True
                ),
                self.missing_levels_label
            ], spacing=16),
            expand=True
        )

    def create_shas_tab(self):
        self.shas_re_start_entry = ft.TextField(
            label="תו/ים בתחילת הכותרת",
            value='\u200F',
            width=160,
            text_align=ft.TextAlign.RIGHT
        )
        self.shas_re_end_entry = ft.TextField(
            label="תו/ים בסוף הכותרת",
            value='.:',
            width=160,
            text_align=ft.TextAlign.RIGHT
        )
        self.shas_gershayim_var = ft.Checkbox(
            label="הגדר גרש/ים כתקינים",
            value=False
        )
        self.shas_missing_levels_label = ft.Text(
            size=14,
            color=ft.Colors.BLUE,
            visible=False
        )
        self.shas_textboxes = self.create_textboxes("shas_")
        return ft.Container(
            content=ft.Column([
                ft.Container(height=16),
                ft.Row([
                    self.re_start_entry,
                    self.re_end_entry,
                    self.gershayim_var,
                    ft.ElevatedButton("בדוק שגיאות", on_click=self.run_regular_check)
                ], spacing=8),
                ft.Container(
                    content=self.create_two_column_layout(self.regular_textboxes),
                    expand=True
                ),
                self.missing_levels_label
            ], spacing=16),
            expand=True
        )

    def create_textboxes(self, prefix=""):
        fields = {
            "unmatched_regex": "כותרות שיש בהן תווים מיותרים",
            "unmatched_tags": "כותרות שאינן לפי הסדר",
            "opening_without_closing": "תגים פותחים ללא תגים סוגרים",
            "closing_without_opening": "תגים סוגרים ללא תגים פותחים",
            "heading_errors": "טקסט שאינו חלק מכותרת, שנמצא באותה שורה עם הכותרת"
        }
        textboxes = {}
        for key, label in fields.items():
            textboxes[prefix + key] = ft.TextField(
                label=label,
                multiline=True,
                read_only=True,
                min_lines=4,
                max_lines=8,
                expand=True,
                text_align=ft.TextAlign.RIGHT
            )
        return textboxes

    def create_two_column_layout(self, textboxes):
        keys = list(textboxes.keys())
        right_column = ft.Column([
            textboxes[keys[0]],  # unmatched_regex
            textboxes[keys[1]],  # unmatched_tags
        ], expand=True, spacing=8)
        left_column = ft.Column([
            textboxes[keys[2]],  # opening_without_closing
            textboxes[keys[3]],  # closing_without_opening
            textboxes[keys[4]],  # heading_errors
        ], expand=True, spacing=8)
        return ft.Row([
            right_column,
            ft.VerticalDivider(width=16, color=ft.Colors.GREY_400),
            left_column
        ], expand=True, alignment=ft.MainAxisAlignment.CENTER)

    def run_regular_check(self, e):
        self.run_check(
            self.re_start_entry.value,
            self.re_end_entry.value,
            self.gershayim_var.value,
            self.regular_textboxes,
            self.missing_levels_label,
            False
        )

    def run_shas_check(self, e):
        self.run_check(
            self.shas_re_start_entry.value,
            self.shas_re_end_entry.value,
            self.shas_gershayim_var.value,
            self.shas_textboxes,
            self.shas_missing_levels_label,
            True
        )

    def run_check(self, re_start, re_end, gershayim, textboxes, missing_label, is_shas):
        file_path = self.get_selected_file_name()
        if not file_path:
            return
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                html_content = file.read()
                lines = html_content.splitlines()
            LRM = '\u202B'
            opening_without_closing_list = []
            closing_without_opening_list = []
            heading_errors_list = []
            for line_number, line in enumerate(lines, start=1):
                self.check_tags(line, line_number, opening_without_closing_list, closing_without_opening_list)
                self.check_heading_errors(line, line_number, heading_errors_list)
            unmatched_regex, unmatched_tags, missing_levels = self.process_html(
                html_content, re_start, re_end, gershayim, is_shas)
            prefix = "shas_" if is_shas else ""
            textboxes[prefix + "unmatched_regex"].value = "\n".join(unmatched_regex) or "לא נמצאו שגיאות"
            textboxes[prefix + "unmatched_tags"].value = "\n".join(unmatched_tags) or "לא נמצאו שגיאות"
            textboxes[prefix + "opening_without_closing"].value = "\n".join(opening_without_closing_list) or "לא נמצאו שגיאות"
            textboxes[prefix + "closing_without_opening"].value = "\n".join(closing_without_opening_list) or "לא נמצאו שגיאות"
            textboxes[prefix + "heading_errors"].value = "\n".join(heading_errors_list) or "לא נמצאו שגיאות"
            self.update_missing_levels_label(missing_levels, missing_label)
            self.page.update()
        except Exception as e:
            print(f"Error: {str(e)}")

    def check_tags(self, line, line_number, opening_list, closing_list):
        all_tags = []
        for match in re.finditer(r'<(/?\w+)>', line):
            tag = match.group(1)
            position = match.start()
            if tag.startswith('/'):
                all_tags.append(('close', tag[1:], position))
            else:
                all_tags.append(('open', tag, position))
        all_tags.sort(key=lambda x: x[2])
        open_stack = []
        for tag_type, tag_name, position in all_tags:
            if tag_type == 'open':
                open_stack.append(tag_name)
            else:
                found = False
                for i in range(len(open_stack) - 1, -1, -1):
                    if open_stack[i] == tag_name:
                        open_stack.pop(i)
                        found = True
                        break
                if not found:
                    closing_list.append(
                        f"שורה {line_number}: </{tag_name}> || {line.strip()}"
                    )
        for tag in open_stack:
            opening_list.append(
                f"שורה {line_number}: <{tag}> || {line.strip()}"
            )

    def check_heading_errors(self, line, line_number, errors_list):
        for tag in ["h2", "h3", "h4", "h5", "h6"]:
            heading_pattern = rf'<{tag}>.*?</{tag}>'
            heading_match = re.search(heading_pattern, line)
            if heading_match:
                start, end = heading_match.span()
                before = line[:start].strip()
                after = line[end:].strip()
                if before or after:
                    errors_list.append(f"שורה {line_number}: {line.strip()}")

    def process_html(self, html_content, re_start, re_end, gershayim, is_shas):
        soup = BeautifulSoup(html_content, 'html.parser')
        if re_start and re_end:
            pattern = re.compile(f"^[{re.escape(re_start)}]*[א-ת]([א-ת \-]*[א-ת])?[{re.escape(re_end)}]*$")
        elif re_start:
            pattern = re.compile(f"^[{re.escape(re_start)}]*[א-ת]([א-ת \-]*[א-ת])?$")
        elif re_end:
            pattern = re.compile(f"^[א-ת]([א-ת \-]*[א-ת])?[{re.escape(re_end)}]*$")
        else:
            pattern = re.compile(r"^[א-ת]([א-ת \-]*[א-ת])?$")
        unmatched_regex = []
        unmatched_tags = []
        missing_levels = []
        for i in range(2, 7):
            tags = soup.find_all(f"h{i}")
            if not tags:
                missing_levels.append(i)
                continue
            step = 2 if is_shas else 1
            for index in range(0, len(tags) - step, step):
                current_tag = tags[index].string or ""
                next_tag = tags[index + step].string or ""
                if not current_tag or not next_tag:
                    continue
                current_heading_parts = current_tag.split()
                next_heading_parts = next_tag.split()
                current_heading = current_heading_parts[1] if len(current_heading_parts) > 1 else current_tag
                next_heading = next_heading_parts[1] if len(next_heading_parts) > 1 else next_tag
                if not re.match(pattern, current_tag):
                    if not (gershayim and ("'" in current_tag or '"' in current_tag)):
                        unmatched_regex.append(current_tag)
                if "'" in current_heading or '"' in current_heading:
                    unmatched_tags.append(current_heading)
                if not gematriapy.to_number(current_heading) + step == gematriapy.to_number(next_heading):
                    unmatched_tags.append(f"כותרת נוכחית - {current_tag} || כותרת הבאה - {next_tag}")
        return unmatched_regex, unmatched_tags, missing_levels

    def update_missing_levels_label(self, missing_levels, label):
        if not missing_levels:
            label.visible = False
            label.value = ""
        else:
            levels_str = ", ".join(map(str, missing_levels))
            if len(missing_levels) == 1:
                text = f"מידע: אין בקובץ כותרת ברמה {levels_str}"
            else:
                text = f"מידע: אין בקובץ כותרות ברמות - {levels_str}"
            label.value = text
            label.visible = True

    def get_view(self):
        return self.layout


# המרת תמונה לטקסט    
import base64
import urllib.request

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
        import pyperclip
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
# חלון אודות

class AboutDialogFlet:
    def __init__(self, page):
        self.page = page
        def open_url(e):
           page.launch_url(e.data)
        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("אודות התוכנה", size=24, weight="bold", text_align=ft.TextAlign.CENTER),
            content=ft.Column([
                ft.Text("עריכת ספרי דיקטה עבור אוצריא", size=20, weight="bold", text_align=ft.TextAlign.CENTER),
                ft.Text("גירסה: 3.8.0", size=14, text_align=ft.TextAlign.CENTER),  # שנה לגרסה שלך
                ft.Text("תאריך כ אלול תשפה", size=14, text_align=ft.TextAlign.CENTER),
                ft.Text("נכתב על ידי 'מתנדבי אוצריא', להצלחת לומדי התורה הקדושה", size=15, text_align=ft.TextAlign.CENTER),
                ft.Text("ניתן להוריד את הגירסא האחרונה, וכן קובץ הדרכה:", size=15, text_align=ft.TextAlign.CENTER),
                ft.Markdown(
                    '[GitHub](https://github.com/YOSEFTT/EditingDictaBooks/releases ) | '
                    '[מתמחים טופ](https://mitmachim.top/topic/77509/%D7%94%D7%A1%D7%91%D7%A8-%D7%94%D7%95%D7%A1%D7%A4%D7%AA-%D7%95%D7%98%D7%99%D7%A4%D7%95%D7%9C-%D7%91%D7%A1%D7%A4%D7%A8%D7%99%D7%9D-%D7%9C-%D7%90%D7%95%D7%A6%D7%A8%D7%99%D7%90-%D7%9B%D7%A2%D7%AA-%D7%96%D7%94-%D7%A7%D7%9C ) | '
                    '[דרייב 1](http://did.li/dicta-library) | [דרייב 2](https://drive.google.com/open?id=1Sqj3sCyYJnVB60KAZxgmDNO7x52qoVm6&usp=drive_fs)',
                    extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                    on_tap_link=open_url,
                    selectable=True
                ),
                ft.Text("אפשר לבקש את התוכנה ולקבל תמיכה במייל:", size=15, text_align=ft.TextAlign.CENTER),
                ft.Container(
                    content=ft.Markdown('[otzaria.1@gmail.com](mailto:otzaria.1@gmail.com)', selectable=True),
                    alignment=ft.alignment.center
                ),
            ], tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            actions=[
                ft.TextButton("סגור", on_click=lambda e: self.close())
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )      

    def open(self):
        self.page.open(self.dialog) 
        self.page.update()

    def close(self):
        self.dialog.open = False
        self.page.update()
        
# מחלקה ראשית    


def main(page: ft.Page):
    page.title = "עורך הספרים לאוצריא"
    page.rtl = True
    page.window_width = 1500
    page.window_height = 1200
    page.padding = 0
    page.spacing = 0
    page.bgcolor = ft.Colors.WHITE
    page.theme = ft.Theme(font_family="David Libre")

    def create_book_tab(tab_name="כרטיסייה חדשה", initial_file_path=None):
        selected_file_name = ft.Text(tab_name, size=18, weight="w500", text_align=ft.TextAlign.CENTER, expand=True)
        file_path = initial_file_path
        font_size = 18  # גודל ברירת מחדל
        list_view = ft.ListView(expand=True, spacing=0)
        current_list_view = list_view  # משתנה שישמור את התצוגה הנוכחית
        raw_mode = False  # מצב ברירת מחדל: רגיל

        raw_text_field = ft.TextField(
            multiline=True,
            read_only=False,
            expand=True,
            min_lines=30,
            max_lines=999,
            bgcolor=ft.Colors.WHITE,
            border=ft.InputBorder.NONE,
            visible=True
        )   
        
        list_container = ft.Container(
            content=list_view,
            expand=True,
            bgcolor=ft.Colors.AMBER_50,
            padding=20,
            margin=ft.Margin(32, 6, 0, 24),
            border=ft.border.all(2, ft.Colors.GREY_400),
            border_radius=8,
            alignment=ft.alignment.top_left,
        )
        headings = []
        sections = []

        def update_list_container():
            if raw_mode and file_path:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        raw_text_field.value = f.read()
                except Exception as ex:
                    raw_text_field.value = f"שגיאה בטעינת הקובץ: {ex}"
                list_container.content = raw_text_field
                list_container.bgcolor = ft.Colors.WHITE
            else:
                # השתמש תמיד בתצוגה הנוכחית
                list_container.content = current_list_view
                list_container.bgcolor = ft.Colors.AMBER_50
            page.update()

        def save_raw_text(e=None):
            nonlocal raw_mode
            if file_path and raw_mode:
                try:
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(raw_text_field.value)
                    snack = ft.SnackBar(
                        ft.Text("הקובץ נשמר בהצלחה!", text_align=ft.TextAlign.CENTER),
                        bgcolor=ft.Colors.GREEN_400,
                        duration=1500
                    )
                    page.open(snack)
                    # מעבר למצב תצוגה רגיל
                    raw_mode = False
                    raw_mode_btn.selected = False
                    update_list_container()
                    refresh_view()
                except Exception as ex:
                    snack = ft.SnackBar(
                        ft.Text(f"שגיאה בשמירה: {ex}", text_align=ft.TextAlign.CENTER),
                        bgcolor=ft.Colors.RED_400,
                        duration=2500
                    )
                    page.open(snack)
                page.update()     

        def toggle_raw_mode(e=None):
            nonlocal raw_mode
            raw_mode = not raw_mode
            raw_mode_btn.selected = raw_mode
            update_list_container()   

        def refresh_view():
            if file_path:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        sections.clear()
                        headings.clear()
                        for idx, line in enumerate(f):
                            line = line.rstrip('\n')
                            sections.append(line)
                            m = re.match(r"<h([1-6])>(.*?)</h\1>", line.strip())
                            if m:
                                headings.append((m.group(2), idx, int(m.group(1))))
                    if not raw_mode:
                        show_section(0)
                    update_navigation()
                except Exception as ex:
                    list_view.controls.clear()
                    list_view.controls.append(
                        ft.Text(f"שגיאה בטעינת הקובץ: {ex}", color=ft.Colors.RED)
                    )
                page.update()
                update_list_container()

        font_size_text = ft.Text(f"{font_size}", size=16)
        def increase_font_size(e):
            nonlocal font_size
            font_size = min(font_size + 2, 48)
            font_size_text.value = f"{font_size}"
            show_section(0)
            page.update()

        def decrease_font_size(e):
            nonlocal font_size
            font_size = max(font_size - 2, 10)
            font_size_text.value = f"{font_size}"
            show_section(0)
            page.update()             

        def on_hover_factory(container, base_color, hover_color):
            def on_hover(e):
                # בדוק שה־container עדיין קיים ברשימה
                if container in list_view.controls:
                    container.bgcolor = hover_color if e.data == "true" else base_color
                    page.update()
            return on_hover

        search_results = set()

        def search_in_book(query):
            nonlocal search_results
            search_results.clear()
            if not query or not sections:
                show_section(0)
                return
            query_lower = query.strip().lower()
            for idx, line in enumerate(sections):
                if query_lower in line.lower():
                    search_results.add(idx)
            show_section(0)
                

        def html_line_to_control(line, idx):
            base_color = ft.Colors.AMBER_50
            hover_color = ft.Colors.GREY_200
            line = line.strip()
            margin = ft.Margin(4, 4, 4, 4)
            font = "Frank Ruehl CLM"

            if line.startswith("<h1>") and line.endswith("</h1>"):
                text = line[4:-5]
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Text(text,size=font_size+10, weight="bold", text_align=ft.TextAlign.RIGHT, font_family=font),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            elif line.startswith("<h2>") and line.endswith("</h2>"):
                text = line[4:-5]
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Text(text, size=font_size+4, weight="bold", text_align=ft.TextAlign.RIGHT, font_family=font),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            elif line.startswith("<h3>") and line.endswith("</h3>"):
                text = line[4:-5]
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Text(text, size=font_size+2, weight="bold", text_align=ft.TextAlign.RIGHT, font_family=font),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            elif line.startswith("<p>") and line.endswith("</p>"):
                text = line[3:-4]
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Text(text, size=font_size, text_align=ft.TextAlign.RIGHT, font_family=font),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            elif line.startswith("<li>") and line.endswith("</li>"):
                text = line[4:-5]
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Row([
                        ft.Text("•", size=font_size, font_family=font),
                        ft.Text(text, size=font_size, text_align=ft.TextAlign.RIGHT, font_family=font)
                    ], alignment=ft.MainAxisAlignment.END),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            else:
                c = ft.Container(
                    key=f"row_{idx}",
                    content=ft.Text(line, size=font_size, text_align=ft.TextAlign.RIGHT, font_family=font),
                    bgcolor=base_color,
                    padding=10,
                    margin=margin,
                    ink=True,
                    on_click=lambda e, i=idx: print(f"נלחצה שורה {i+1}"),
                )
            c.on_hover = on_hover_factory(c, base_color, hover_color)
            return c
        
        def show_section(start_idx=0):
            nonlocal current_list_view
            new_list_view = ft.ListView(expand=True, spacing=0)
            for idx, line in enumerate(sections[start_idx:], start=start_idx):
                control = html_line_to_control(line, idx)
                new_list_view.controls.append(control)
            current_list_view = new_list_view  # שמור את התצוגה הנוכחית
            list_container.content = current_list_view
            page.update()

        def load_file(e):
            list_view.controls.clear()
            headings.clear()
            sections.clear()
            nonlocal file_path
            if e.files:
                file_path = e.files[0].path
                book_name = os.path.splitext(e.files[0].name)[0]
                selected_file_name.value = book_name
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        for idx, line in enumerate(f):
                            line = line.rstrip('\n')
                            sections.append(line)
                            m = re.match(r"<h([1-6])>(.*?)</h\1>", line.strip())
                            if m:
                                headings.append((m.group(2), idx, int(m.group(1))))
                    show_section(0)
                except Exception as ex:
                    list_view.controls.append(
                        ft.Text(f"שגיאה בטעינת הקובץ: {ex}", color=ft.Colors.RED)
                    )
                page.update()
                update_navigation()
                update_list_container()

        navigation_list = ft.Column(
            spacing=4,
            expand=True,
            scroll="auto"
        )

        navigation_container = ft.Container(
            content=navigation_list,
            width=200,
            bgcolor=ft.Colors.AMBER_50,
            padding=ft.Padding(16, 16, 16, 16),
            border=ft.border.all(2, ft.Colors.GREY_400),
            border_radius=12,
            alignment=ft.alignment.top_right,
            margin=ft.Margin(16, 8, 330, 24),
        )
        def jump_to_heading(idx):
            nonlocal raw_mode
            if raw_mode:
                raw_mode = False
                raw_mode_btn.selected = False
            show_section(idx)
            update_list_container()
            page.update()

        expanded_h1 = set()  # שמור אילו h1 פתוחים


        def update_navigation():
            navigation_list.controls.clear()
            navigation_list.controls.append(
                ft.Text("ניווט הספר", size=18, weight="bold", color=ft.Colors.BLUE_900, text_align=ft.TextAlign.RIGHT)
            )
            base_color = ft.Colors.AMBER_50
            hover_color = ft.Colors.GREY_200

            def nav_item(title, idx, level):
                c = ft.Container(
                    content=ft.Text(
                        title,
                        text_align=ft.TextAlign.RIGHT,
                        color=ft.Colors.BLUE_900,
                        size=14 + (2 - level) * 2,
                        weight="bold" if level <= 2 else None,
                        max_lines=1,
                        overflow="ellipsis"
                    ),
                    bgcolor=base_color,
                    padding=10,
                    margin=ft.Margin(4 + 16 * (level-1), 4, 4, 4),  # הזחה לפי רמת כותרת
                    width=120, 
                    ink=True,
                    on_click=lambda e, i=idx: jump_to_heading(i),
                )
                c.on_hover = on_hover_factory(c, base_color, hover_color)
                return c

            for i, (title, idx, level) in enumerate(headings):
                if level == 1:
                    is_expanded = idx in expanded_h1
                    btn_expand = ft.IconButton(
                        icon=ft.Icons.EXPAND_MORE if not is_expanded else ft.Icons.EXPAND_LESS,
                        on_click=lambda e, i=idx: toggle_expand(i)
                    )
                    navigation_list.controls.append(
                        ft.Row([
                            nav_item(title, idx, level),
                            btn_expand
                        ], alignment=ft.MainAxisAlignment.END)
                    )
                    if is_expanded:
                        for sub_title, sub_idx, sub_level in headings[i+1:]:
                            if sub_level == 1:
                                break
                            navigation_list.controls.append(
                                nav_item(sub_title, sub_idx, sub_level)
                            )
            page.update()


        def toggle_expand(idx):
            if idx in expanded_h1:
                expanded_h1.remove(idx)
            else:
                expanded_h1.add(idx)
            update_navigation()

        file_picker = ft.FilePicker(on_result=load_file)
        page.overlay.append(file_picker)

        def get_selected_file_name():
            return file_path

        about_dialog = AboutDialogFlet(page)


        raw_mode_btn = ft.IconButton(
            icon=ft.Icons.CODE,
            tooltip="מצב טקסט גולמי",
            selected=raw_mode,
            on_click=toggle_raw_mode
        )
   
        save_btn = ft.IconButton(
            icon=ft.Icons.SAVE,
            tooltip="שמור טקסט גולמי",
            on_click=save_raw_text
        )      
        
        top_bar = ft.Container(
            content=ft.Row(
                [
                    ft.ElevatedButton(
                        "בחר קובץ",
                        icon=ft.Icons.UPLOAD_FILE,
                        on_click=lambda _: file_picker.pick_files(),
                    ),
                    selected_file_name,
                    save_btn,
                    raw_mode_btn,
                    ft.IconButton(
                        icon=ft.Icons.ADD,
                        tooltip="הגדל גופן",
                        on_click=increase_font_size
                    ),
                    ft.IconButton(
                        icon=ft.Icons.REMOVE,
                        tooltip="הקטן גופן",
                        on_click=decrease_font_size
                    ),
                    font_size_text,
                    ft.IconButton(
                        icon=ft.Icons.INFO_OUTLINED,
                        icon_size=28,
                        tooltip="אודות",
                        style=ft.ButtonStyle(bgcolor=ft.Colors.WHITE),
                        on_click=lambda e: about_dialog.open()
                    ),
                    ft.Container(width=24),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=56,
            bgcolor=ft.Colors.GREY_100,
            padding=ft.Padding(16, 0, 16, 0),
            border=ft.border.only(bottom=ft.BorderSide(1, ft.Colors.GREY_300)),
        )

        toolbar_buttons = []
        popups = []

        # כל כלי מוגדר כפונקציית lambda שמחזירה מופע חדש
        tool1 = lambda: CreateHeadersToolFlet(
            page, gematriapy,
            lambda: AddPageNumberToHeadingToolFlet(page, get_selected_file_name, refresh_view),
            get_selected_file_name,
            refresh_view
        )
        tool2 = lambda: CreateSingleLetterHeadersToolFlet(page, gematriapy, get_selected_file_name, refresh_view)
        tool3 = lambda: AddPageNumberToHeadingToolFlet(page, get_selected_file_name, refresh_view)
        tool4 = lambda: ChangeHeadingLevelToolFlet(page, get_selected_file_name, refresh_view)
        tool5 = lambda: EmphasizeAndPunctuateToolFlet(page, get_selected_file_name, refresh_view)
        tool6 = lambda: CreatePageBHeadersToolFlet(page, get_selected_file_name, refresh_view)
        tool7 = lambda: ReplacePageBHeadersToolFlet(page, get_selected_file_name, refresh_view)
        tool8 = lambda: ImageToHtmlToolFlet(page)
        tool9 = lambda: TextCleanerToolFlet(page, get_selected_file_name, refresh_view)
        tool10 = lambda: DictaSyncToolFlet(page, None)

        # יצירת הפופאפים עם מופע חדש בכל קריאה
        popup1 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("יצירת כותרות", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool1().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=True,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup1)
        page.overlay.append(popup1)

        popup2 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("כותרות אותיות", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool2().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup2)
        page.overlay.append(popup2)

        popup3 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("מספר עמוד", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool3().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup3)
        page.overlay.append(popup3)

        popup4 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("שינוי רמת כותרת", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool4().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup4)
        page.overlay.append(popup4)

        popup5 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("הדגשה וניקוד", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool5().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup5)
        page.overlay.append(popup5)

        popup6 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("כותרות עמוד ב", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool6().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup6)
        page.overlay.append(popup6)

        popup7 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("החלפת עמוד ב", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool7().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup7)
        page.overlay.append(popup7)

        popup8 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("המרת תמונה לטקסט", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool8().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup8)
        page.overlay.append(popup8)

        popup9 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("תיקון שגיאות נפוצות", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool9().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup9)
        page.overlay.append(popup9)

        popup10 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("סנכרון ספרי דיקטה", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool10().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup10)
        page.overlay.append(popup10)
        
        # עדכון יצירת ה-popup_error_checker
        popup_error_checker = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Text("בדיקת שגיאות בכותרות", size=24, weight="w500"),
                            ft.IconButton(
                                icon=ft.Icons.CLOSE,
                                icon_color=ft.Colors.GREY_800,
                                on_click=lambda e: toggle_popup(popup_error_checker, None, e)
                            )
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    ),
                    bgcolor=ft.Colors.PINK_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=HeaderErrorCheckerFlet(page, get_selected_file_name, refresh_view).get_view(),
                    bgcolor=ft.Colors.PINK_50,
                    padding=12,
                    expand=True
                )
            ], expand=True),
            border_radius=8,
            width=1380,
            height=800,
            visible=False,
            bgcolor=ft.Colors.PINK_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(64, 56, 0, 0),
            alignment=ft.alignment.center
        )
        popups.append(popup_error_checker)
        page.overlay.append(popup_error_checker)        

        def toggle_popup(popup, button, e):
            if popup == popup_error_checker:  # אם זה הכלי החדש
                # עדכון הגודל והמיקום של הפופאפ
                #popup.width = 1250  # רוחב גדול יותר
                #popup.height = 600  # גובה גדול יותר
                popup.margin = ft.Margin(26, 75, 64, 28)  # מרווחים מותאמים לכיסוי כל החלון
                popup.alignment = ft.alignment.center  # מרכוז
                popup.bgcolor = ft.Colors.PINK_50  # רקע לבן
                
                # קבלת המופע של HeaderErrorCheckerFlet
                header_error_checker_container = popup.content.controls[1]
                header_error_checker = header_error_checker_container.content
                
                # עדכון הגודל של תיבות הטקסט
                if isinstance(header_error_checker, ft.Column):
                    for control in header_error_checker.controls:
                        if isinstance(control, ft.TextField):
                            control.width = 100
                        # אם יש Row/Column פנימיים, עבור עליהם גם
                        if isinstance(control, (ft.Row, ft.Column)):
                            for sub_control in control.controls:
                                if isinstance(sub_control, ft.TextField):
                                    sub_control.width = 100
                        
                # הצגת הפופאפ
                popup.visible = not popup.visible
            else:  # עבור שאר הכלים
                for p in popups:
                    if p != popup_error_checker:  # התעלם מהכלי החדש בעת סגירת שאר הכלים
                        p.visible = False
                popup.visible = not popup.visible
            page.update()

        tools = [
            ("יצירת כותרות", ft.Icons.TITLE, popup1),
            ("כותרות אותיות", ft.Icons.FORMAT_SIZE, popup2),
            ("מספר עמוד", ft.Icons.FORMAT_LIST_NUMBERED, popup3),
            ("שינוי רמת כותרת", ft.Icons.FORMAT_INDENT_INCREASE, popup4),
            ("הדגשה וניקוד", ft.Icons.FORMAT_BOLD, popup5),
            ("כותרות עמוד ב", ft.Icons.FIND_IN_PAGE, popup6),
            ("החלפת עמוד ב", ft.Icons.SWAP_HORIZ, popup7),
            ("המרת תמונה לטקסט", ft.Icons.IMAGE, popup8),
            ("בדיקת שגיאות", ft.Icons.SPELLCHECK, popup9),
            ("סנכרון ספרי דיקטה", ft.Icons.SYNC, popup10),
            ("בדיקת שגיאות בכותרות", ft.Icons.BUG_REPORT, popup_error_checker), 
        ]

        for name, icon, popup in tools:
            btn = ft.IconButton(
                icon=icon,
                icon_size=24,
                tooltip=name,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=8),
                    padding=12,
                    bgcolor=ft.Colors.GREY_100,
                )
            )
            btn.on_click = lambda e, p=popup, b=btn: toggle_popup(p, b, e)
            toolbar_buttons.append(btn)

        toolbar = ft.Container(
            content=ft.Column(
                toolbar_buttons,
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            width=64,
            bgcolor=ft.Colors.GREY_100,
            border=ft.border.only(right=ft.BorderSide(1, ft.Colors.GREY_400)),
        )

        update_navigation()
        return ft.Column([
            top_bar,
            ft.Row([
                toolbar,
                navigation_container,
                list_container
            ], expand=True)
        ], expand=True)

    page.add(create_book_tab("כרטיסייה חדשה"))

if __name__ == "__main__":
    import flet
    flet.app(target=main)
