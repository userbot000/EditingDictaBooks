import flet as ft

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
                ft.Text("גירסה: 3.8.0", size=14, text_align=ft.TextAlign.CENTER),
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
