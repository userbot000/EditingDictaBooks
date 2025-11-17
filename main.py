# pip install flet gematriapy pyperclip requests beautifulsoup4
import flet as ft
import os
from bs4 import BeautifulSoup
import re
import gematriapy
import pyperclip
import requests


# ייבוא כל המחלקות מהקבצים הנפרדים
from create_headers_tool import CreateHeadersToolFlet
from create_single_letter_headers_tool import CreateSingleLetterHeadersToolFlet
from add_page_number_tool import AddPageNumberToHeadingToolFlet
from change_heading_level_tool import ChangeHeadingLevelToolFlet
from emphasize_and_punctuate_tool import EmphasizeAndPunctuateToolFlet
from create_page_b_headers_tool import CreatePageBHeadersToolFlet
from replace_page_b_headers_tool import ReplacePageBHeadersToolFlet
from text_cleaner_tool import TextCleanerToolFlet
from header_error_checker_tool import HeaderErrorCheckerFlet
from image_to_html_tool import ImageToHtmlToolFlet
from dicta_sync_tool import DictaSyncToolFlet
from about_dialog import AboutDialogFlet
from version_manager import VersionManager, VersionDialogFlet
from ocr_tool import OCRToolFlet

# גרסת התוכנה - משתנה גלובלי מרכזי
VERSION = "3.8.0"

# מחלקה ראשית    


def main(page: ft.Page):
    page.title = "עורך הספרים לאוצריא"
    page.rtl = True
    page.window_width = 1500
    page.window_height = 1200
    page.padding = 0
    page.spacing = 0
    page.bgcolor = "#FFF8E7"  # צהוב חלש חם
    page.theme = ft.Theme(font_family="David Libre")
    
    # קריאת הקובץ האחרון שנפתח
    last_file_path = None
    config_file = "last_opened_file.txt"
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                saved_path = f.read().strip()
                if saved_path and os.path.exists(saved_path):
                    last_file_path = saved_path
    except:
        pass

    def create_book_tab(tab_name="כרטיסייה חדשה", initial_file_path=None):
        selected_file_name = ft.Text(tab_name, size=18, weight="w500", text_align=ft.TextAlign.CENTER, expand=True)
        file_path = initial_file_path
        font_size = 18  # גודל ברירת מחדל
        list_view = ft.ListView(expand=True, spacing=0)
        current_list_view = list_view  # משתנה שישמור את התצוגה הנוכחית
        raw_mode = False  # מצב ברירת מחדל: רגיל
        
        # ניהול גירסאות
        version_manager = VersionManager(initial_file_path) if initial_file_path else None
        version_dialog = None

        raw_text_field = ft.TextField(
            multiline=True,
            read_only=False,
            expand=True,
            min_lines=30,
            max_lines=999,
            bgcolor="#FFF8E7",
            border=ft.InputBorder.NONE,
            visible=True
        )   
        
        list_container = ft.Container(
            content=list_view,
            expand=True,
            bgcolor="#FFF8E7",
            padding=20,
            margin=ft.Margin(32, 6, 0, 24),
            border=ft.border.all(2, "#CCCCCC"),
            border_radius=8,
            alignment=ft.alignment.top_left,
        )
        headings = []
        sections = []

        def update_list_container():
            # השתמש תמיד בתצוגה הנוכחית
            list_container.content = current_list_view
            list_container.bgcolor = "#FFF8E7"
            page.update()

        def save_raw_text(e=None):
            # כפתור זה כבר לא בשימוש - הקובץ נפתח בנוטפד
            pass     

        def toggle_raw_mode(e=None):
            if file_path:
                try:
                    os.startfile(file_path, 'edit')
                except Exception as ex:
                    snack = ft.SnackBar(
                        ft.Text(f"שגיאה בפתיחת הקובץ: {ex}", text_align=ft.TextAlign.CENTER),
                        bgcolor=ft.Colors.RED_400,
                        duration=2500
                    )
                    page.open(snack)
                    page.update()
            else:
                snack = ft.SnackBar(
                    ft.Text("אנא בחר קובץ תחילה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.ORANGE_400,
                    duration=1500
                )
                page.open(snack)
                page.update()   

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
                    show_section(0)
                    update_navigation()
                    # עדכון מספר גירסה
                    if version_manager:
                        update_version_display()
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
            base_color = "#FFF8E7"
            hover_color = "#F5E6D3"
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

        def load_file_direct(file_path_to_load):
            """טעינת קובץ ישירות ללא event"""
            list_view.controls.clear()
            headings.clear()
            sections.clear()
            nonlocal file_path, version_manager, version_dialog
            
            file_path = file_path_to_load
            book_name = os.path.splitext(os.path.basename(file_path))[0]
            selected_file_name.value = book_name
            
            # אתחול ניהול גירסאות
            version_manager = VersionManager(file_path)
            version_dialog = VersionDialogFlet(page, version_manager, refresh_view)
            
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    for idx, line in enumerate(f):
                        line = line.rstrip('\n')
                        sections.append(line)
                        m = re.match(r"<h([1-6])>(.*?)</h\1>", line.strip())
                        if m:
                            headings.append((m.group(2), idx, int(m.group(1))))
                show_section(0)
                
                # שמירת הקובץ האחרון שנפתח
                try:
                    with open("last_opened_file.txt", 'w', encoding='utf-8') as f:
                        f.write(file_path)
                except:
                    pass
                
                # עדכון תצוגת גירסה
                update_version_display()
                    
            except Exception as ex:
                list_view.controls.append(
                    ft.Text(f"שגיאה בטעינת הקובץ: {ex}", color=ft.Colors.RED)
                )
            page.update()
            update_navigation()
            update_list_container()
        
        def load_file(e):
            """טעינת קובץ מ-file picker"""
            if e.files:
                load_file_direct(e.files[0].path)

        navigation_list = ft.Column(
            spacing=4,
            expand=True,
            scroll="auto"
        )

        navigation_container = ft.Container(
            content=navigation_list,
            width=200,
            bgcolor="#FFF8E7",
            padding=ft.Padding(16, 16, 16, 16),
            border=ft.border.all(2, "#CCCCCC"),
            border_radius=12,
            alignment=ft.alignment.top_right,
            margin=ft.Margin(16, 8, 330, 24),
        )
        def jump_to_heading(idx):
            show_section(idx)
            update_list_container()
            page.update()

        expanded_h1 = set()  # שמור אילו h1 פתוחים


        def update_navigation():
            navigation_list.controls.clear()
            navigation_list.controls.append(
                ft.Text("ניווט הספר", size=18, weight="bold", color=ft.Colors.BLUE_900, text_align=ft.TextAlign.RIGHT)
            )
            base_color = ft.Colors.GREY_50
            hover_color = ft.Colors.GREY_200

            def nav_item(title, idx, level):
                c = ft.Container(
                    content=ft.Text(
                        title,
                        text_align=ft.TextAlign.RIGHT,
                        color="#8B4513",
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

        # תצוגת גירסה - מינימליסטית כחולה
        version_text = ft.Text("v1", size=14, color=ft.Colors.BLUE_700)
        version_button = ft.Container(
            content=version_text,
            padding=ft.Padding(8, 4, 8, 4),
            border_radius=4,
            border=ft.border.all(1, ft.Colors.BLUE_300),
            tooltip="לחץ לניהול גירסאות",
            ink=True,
            on_click=lambda e: open_version_dialog()
        )
        
        def update_version_display():
            """עדכון תצוגת מספר הגירסה"""
            if version_manager:
                current_version = version_manager.get_current_version()
                version_text.value = f"v{current_version}"
                page.update()
        
        def open_version_dialog():
            """פתיחת דיאלוג ניהול גירסאות"""
            if version_dialog:
                version_dialog.open()
            else:
                snack = ft.SnackBar(
                    ft.Text("אנא בחר קובץ תחילה", text_align=ft.TextAlign.CENTER),
                    bgcolor=ft.Colors.ORANGE_400,
                    duration=1500
                )
                page.open(snack)
                page.update()

        raw_mode_btn = ft.IconButton(
            icon=ft.Icons.EDIT_NOTE,
            tooltip="פתח בנוטפד",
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
                    ft.IconButton(
                        icon=ft.Icons.FOLDER_OPEN,
                        tooltip="בחר קובץ",
                        icon_size=24,
                        on_click=lambda _: file_picker.pick_files(),
                    ),
                    selected_file_name,
                    version_button,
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
                        on_click=lambda e: about_dialog.open()
                    ),
                    ft.Container(width=24),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=56,
            bgcolor="#FFF8E7",
            padding=ft.Padding(16, 0, 16, 0),
            border=ft.border.only(bottom=ft.BorderSide(1, "#CCCCCC")),
        )

        toolbar_buttons = []
        popups = []

        def save_version_and_refresh(description=""):
            """שמירת גירסה ורענון התצוגה"""
            if version_manager:
                version_manager.save_version(description)
                update_version_display()
            refresh_view()
        
        # כל כלי מוגדר כפונקציית lambda שמחזירה מופע חדש
        tool1 = lambda: CreateHeadersToolFlet(
            page, gematriapy,
            lambda: AddPageNumberToHeadingToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("הוספת מספר עמוד")),
            get_selected_file_name,
            lambda: save_version_and_refresh("יצירת כותרות")
        )
        tool2 = lambda: CreateSingleLetterHeadersToolFlet(page, gematriapy, get_selected_file_name, lambda: save_version_and_refresh("כותרות אותיות"))
        tool3 = lambda: AddPageNumberToHeadingToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("הוספת מספר עמוד"))
        tool4 = lambda: ChangeHeadingLevelToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("שינוי רמת כותרת"))
        tool5 = lambda: EmphasizeAndPunctuateToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("הדגשה וניקוד"))
        tool6 = lambda: CreatePageBHeadersToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("כותרות עמוד ב"))
        tool7 = lambda: ReplacePageBHeadersToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("החלפת עמוד ב"))
        tool8 = lambda: ImageToHtmlToolFlet(page)
        tool9 = lambda: TextCleanerToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("תיקון שגיאות"))
        tool10 = lambda: DictaSyncToolFlet(page, None)
        tool11 = lambda: OCRToolFlet(page, get_selected_file_name, lambda: save_version_and_refresh("OCR"), load_file_direct)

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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
                    content=ft.Text("המרת תמונה ל-HTML", size=24, weight="w500"),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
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

        popup11 = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Text("OCR - זיהוי תווים אופטי", size=24, weight="w500"),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=8, top_right=8)
                ),
                ft.Container(
                    content=tool11().get_view(),
                    bgcolor=ft.Colors.AMBER_50,
                    padding=12,
                    expand=True
                )
            ], expand=True, scroll=ft.ScrollMode.HIDDEN),
            border_radius=8,
            width=320,
            visible=False,
            offset=ft.Offset(-0.2, 0),
            bgcolor=ft.Colors.AMBER_50,
            border=ft.border.all(1, ft.Colors.GREY_400),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.GREY_200),
            margin=ft.Margin(0, 75, 0, 30)
        )
        popups.append(popup11)
        page.overlay.append(popup11)
        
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
            ("המרת תמונה ל-HTML", ft.Icons.IMAGE, popup8),
            ("בדיקת שגיאות", ft.Icons.SPELLCHECK, popup9),
            ("סנכרון ספרי דיקטה", ft.Icons.SYNC, popup10),
            ("OCR", ft.Icons.DOCUMENT_SCANNER, popup11),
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
                )
            )
            btn.on_click = lambda e, p=popup, b=btn: toggle_popup(p, b, e)
            toolbar_buttons.append(btn)

        toolbar = ft.Container(
            content=ft.Column(
                toolbar_buttons,
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=64,
            bgcolor=ft.Colors.TRANSPARENT,
            border=None,
        )

        update_navigation()
        
        # טעינת קובץ אוטומטית אם הועבר initial_file_path
        if initial_file_path and os.path.exists(initial_file_path):
            try:
                # אתחול ניהול גירסאות
                version_manager = VersionManager(initial_file_path)
                version_dialog = VersionDialogFlet(page, version_manager, refresh_view)
                
                with open(initial_file_path, "r", encoding="utf-8") as f:
                    for idx, line in enumerate(f):
                        line = line.rstrip('\n')
                        sections.append(line)
                        m = re.match(r"<h([1-6])>(.*?)</h\1>", line.strip())
                        if m:
                            headings.append((m.group(2), idx, int(m.group(1))))
                show_section(0)
                update_navigation()
                update_list_container()
                update_version_display()
            except:
                pass
        
        return ft.Column([
            top_bar,
            ft.Row([
                toolbar,
                navigation_container,
                list_container
            ], expand=True)
        ], expand=True)

    # טעינת הקובץ האחרון אם קיים
    if last_file_path:
        book_name = os.path.splitext(os.path.basename(last_file_path))[0]
        page.add(create_book_tab(book_name, last_file_path))
    else:
        page.add(create_book_tab("כרטיסייה חדשה"))

if __name__ == "__main__":
    import flet
    flet.app(target=main)
