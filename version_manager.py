# ניהול גירסאות קבצים
import os
import shutil
import json
from datetime import datetime
import flet as ft


class VersionManager:
    def __init__(self, file_path):
        self.file_path = file_path
        self.versions_dir = None
        self.metadata_file = None
        self.metadata = {}
        
        if file_path:
            self._init_version_system()
    
    def _init_version_system(self):
        """יצירת תיקיית גירסאות ומטא-דאטה"""
        if not self.file_path:
            return
            
        base_dir = os.path.dirname(self.file_path)
        filename = os.path.basename(self.file_path)
        name_without_ext = os.path.splitext(filename)[0]
        
        # תיקיית גירסאות מוסתרת
        self.versions_dir = os.path.join(base_dir, f".versions_{name_without_ext}")
        os.makedirs(self.versions_dir, exist_ok=True)
        
        # קובץ מטא-דאטה
        self.metadata_file = os.path.join(self.versions_dir, "metadata.json")
        self._load_metadata()
        
        # אם זו הפעם הראשונה, צור גירסה ראשונית
        if not self.metadata.get("versions"):
            self.save_version("גירסה ראשונית")
    
    def _load_metadata(self):
        """טעינת מטא-דאטה מקובץ"""
        if os.path.exists(self.metadata_file):
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    self.metadata = json.load(f)
            except:
                self.metadata = {"versions": [], "current_version": 1}
        else:
            self.metadata = {"versions": [], "current_version": 1}
    
    def _save_metadata(self):
        """שמירת מטא-דאטה לקובץ"""
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)
    
    def save_version(self, description=""):
        """שמירת גירסה חדשה"""
        if not self.file_path or not os.path.exists(self.file_path):
            return None
        
        version_num = len(self.metadata.get("versions", [])) + 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # שמירת הקובץ
        version_filename = f"v{version_num}_{os.path.basename(self.file_path)}"
        version_path = os.path.join(self.versions_dir, version_filename)
        shutil.copy2(self.file_path, version_path)
        
        # עדכון מטא-דאטה
        version_info = {
            "version": version_num,
            "timestamp": timestamp,
            "description": description,
            "filename": version_filename,
            "size": os.path.getsize(version_path)
        }
        
        if "versions" not in self.metadata:
            self.metadata["versions"] = []
        
        self.metadata["versions"].append(version_info)
        self.metadata["current_version"] = version_num
        self._save_metadata()
        
        return version_num
    
    def get_current_version(self):
        """קבלת מספר הגירסה הנוכחית"""
        return self.metadata.get("current_version", 1)
    
    def get_all_versions(self):
        """קבלת רשימת כל הגירסאות"""
        return self.metadata.get("versions", [])
    
    def restore_version(self, version_num):
        """שחזור גירסה ספציפית"""
        versions = self.metadata.get("versions", [])
        version_info = next((v for v in versions if v["version"] == version_num), None)
        
        if not version_info:
            return False
        
        version_path = os.path.join(self.versions_dir, version_info["filename"])
        if not os.path.exists(version_path):
            return False
        
        # שמירת גירסה נוכחית לפני שחזור
        self.save_version(f"לפני שחזור לגירסה {version_num}")
        
        # שחזור הגירסה
        shutil.copy2(version_path, self.file_path)
        self.metadata["current_version"] = version_num
        self._save_metadata()
        
        return True
    
    def delete_version(self, version_num):
        """מחיקת גירסה ספציפית"""
        if version_num == self.get_current_version():
            return False, "לא ניתן למחוק את הגירסה הנוכחית"
        
        versions = self.metadata.get("versions", [])
        version_info = next((v for v in versions if v["version"] == version_num), None)
        
        if not version_info:
            return False, "גירסה לא נמצאה"
        
        # מחיקת הקובץ
        version_path = os.path.join(self.versions_dir, version_info["filename"])
        if os.path.exists(version_path):
            os.remove(version_path)
        
        # עדכון מטא-דאטה
        self.metadata["versions"] = [v for v in versions if v["version"] != version_num]
        self._save_metadata()
        
        return True, "הגירסה נמחקה בהצלחה"
    
    def get_version_count(self):
        """קבלת מספר הגירסאות"""
        return len(self.metadata.get("versions", []))


class VersionDialogFlet:
    def __init__(self, page, version_manager, on_restore_callback=None):
        self.page = page
        self.version_manager = version_manager
        self.on_restore_callback = on_restore_callback
        
        # כותרות עמודות
        self.header_row = ft.Container(
            content=ft.Row([
                ft.Text("גירסה", size=12, weight="bold", color=ft.Colors.GREY_700, width=40),
                ft.Text("שעה", size=12, weight="bold", color=ft.Colors.GREY_700, width=70),
                ft.Text("תיאור", size=12, weight="bold", color=ft.Colors.GREY_700, expand=True),
                ft.Text("גודל", size=12, weight="bold", color=ft.Colors.GREY_700, width=60, text_align=ft.TextAlign.LEFT),
                ft.Container(width=80)  # מקום לכפתורים
            ], spacing=8),
            padding=ft.Padding(12, 8, 12, 8),
            bgcolor=ft.Colors.GREY_100,
            border_radius=4
        )
        
        self.versions_list = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=2,
            expand=True
        )
        
        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("ניהול גירסאות", size=20, weight="bold", text_align=ft.TextAlign.CENTER),
            content=ft.Container(
                content=ft.Column([
                    self.header_row,
                    ft.Divider(height=1, color=ft.Colors.GREY_300),
                    ft.Container(
                        content=self.versions_list,
                        expand=True
                    )
                ], spacing=0, expand=True),
                width=650,
                height=350
            ),
            actions=[
                ft.TextButton("סגור", on_click=lambda e: self.close())
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )
    
    def _create_version_card(self, version_info, is_current):
        """יצירת שורת גירסה קומפקטית"""
        version_num = version_info["version"]
        timestamp = version_info["timestamp"]
        description = version_info.get("description", "")
        size_kb = version_info.get("size", 0) / 1024
        
        # כפתורים קטנים
        restore_btn = ft.IconButton(
            icon=ft.Icons.RESTORE,
            icon_size=18,
            tooltip="שחזר",
            on_click=lambda e: self._restore_version(version_num),
            disabled=is_current,
            style=ft.ButtonStyle(padding=4)
        )
        
        delete_btn = ft.IconButton(
            icon=ft.Icons.DELETE_OUTLINE,
            icon_size=18,
            tooltip="מחק",
            icon_color=ft.Colors.RED_400 if not is_current else ft.Colors.GREY_400,
            on_click=lambda e: self._delete_version(version_num),
            disabled=is_current,
            style=ft.ButtonStyle(padding=4)
        )
        
        # שורה אחת קומפקטית
        row = ft.Container(
            content=ft.Row([
                ft.Text(f"v{version_num}", size=14, weight="bold", width=40),
                ft.Text(timestamp.split()[1], size=13, color=ft.Colors.GREY_600, width=70),
                ft.Text(description, size=13, expand=True, no_wrap=False),
                ft.Text(f"{size_kb:.0f}KB", size=12, color=ft.Colors.GREY_500, width=60, text_align=ft.TextAlign.LEFT),
                ft.Row([restore_btn, delete_btn], spacing=0, tight=True)
            ], spacing=8, alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ft.Colors.BLUE_50 if is_current else None,
            padding=ft.Padding(12, 6, 12, 6),
            border_radius=4,
            border=ft.border.all(1, ft.Colors.BLUE_300) if is_current else None
        )
        
        return row
    
    def _restore_version(self, version_num):
        """שחזור גירסה"""
        success = self.version_manager.restore_version(version_num)
        if success:
            snack = ft.SnackBar(
                ft.Text(f"הגירסה {version_num} שוחזרה בהצלחה!", text_align=ft.TextAlign.CENTER),
                bgcolor=ft.Colors.GREEN_400,
                duration=2000
            )
            self.page.open(snack)
            self.close()
            if self.on_restore_callback:
                self.on_restore_callback()
        else:
            snack = ft.SnackBar(
                ft.Text("שגיאה בשחזור הגירסה", text_align=ft.TextAlign.CENTER),
                bgcolor=ft.Colors.RED_400,
                duration=2000
            )
            self.page.open(snack)
        self.page.update()
    
    def _delete_version(self, version_num):
        """מחיקת גירסה"""
        success, message = self.version_manager.delete_version(version_num)
        snack = ft.SnackBar(
            ft.Text(message, text_align=ft.TextAlign.CENTER),
            bgcolor=ft.Colors.GREEN_400 if success else ft.Colors.RED_400,
            duration=2000
        )
        self.page.open(snack)
        if success:
            self._refresh_versions()
        self.page.update()
    
    def _refresh_versions(self):
        """רענון רשימת הגירסאות"""
        self.versions_list.controls.clear()
        versions = self.version_manager.get_all_versions()
        current_version = self.version_manager.get_current_version()
        
        # מיון הגירסאות מהחדש לישן
        versions_sorted = sorted(versions, key=lambda v: v["version"], reverse=True)
        
        for version_info in versions_sorted:
            is_current = version_info["version"] == current_version
            card = self._create_version_card(version_info, is_current)
            self.versions_list.controls.append(card)
        
        self.page.update()
    
    def open(self):
        """פתיחת הדיאלוג"""
        self._refresh_versions()
        self.page.open(self.dialog)
        self.page.update()
    
    def close(self):
        """סגירת הדיאלוג"""
        self.dialog.open = False
        self.page.update()
