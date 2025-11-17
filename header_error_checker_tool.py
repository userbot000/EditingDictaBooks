import flet as ft
import re
from bs4 import BeautifulSoup
import gematriapy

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
                    self.shas_re_start_entry,
                    self.shas_re_end_entry,
                    self.shas_gershayim_var,
                    ft.ElevatedButton("בדוק שגיאות", on_click=self.run_shas_check)
                ], spacing=8),
                ft.Container(
                    content=self.create_two_column_layout(self.shas_textboxes),
                    expand=True
                ),
                self.shas_missing_levels_label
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
            textboxes[keys[0]],
            textboxes[keys[1]],
        ], expand=True, spacing=8)
        left_column = ft.Column([
            textboxes[keys[2]],
            textboxes[keys[3]],
            textboxes[keys[4]],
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
