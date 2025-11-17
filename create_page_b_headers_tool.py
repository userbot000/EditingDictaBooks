# יצירת כותרת עמוד ב
import re
import flet as ft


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

    def build_tag_agnostic_pattern(self, word, optional_end_chars="['\"']*"):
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
