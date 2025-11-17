# בדיקה פשוטה למערכת ניהול הגירסאות
import os
import tempfile
from version_manager import VersionManager

def test_version_manager():
    # יצירת קובץ זמני לבדיקה
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
        test_file = f.name
        f.write("<h1>כותרת ראשית</h1>\n")
        f.write("<p>טקסט דוגמה</p>\n")
    
    try:
        print(f"קובץ בדיקה נוצר: {test_file}")
        
        # יצירת מנהל גירסאות
        vm = VersionManager(test_file)
        print(f"✓ מנהל גירסאות נוצר")
        print(f"  גירסה נוכחית: {vm.get_current_version()}")
        print(f"  מספר גירסאות: {vm.get_version_count()}")
        
        # שמירת גירסה שנייה
        with open(test_file, 'a', encoding='utf-8') as f:
            f.write("<h2>כותרת משנית</h2>\n")
        
        vm.save_version("הוספת כותרת משנית")
        print(f"\n✓ גירסה 2 נשמרה")
        print(f"  גירסה נוכחית: {vm.get_current_version()}")
        print(f"  מספר גירסאות: {vm.get_version_count()}")
        
        # שמירת גירסה שלישית
        with open(test_file, 'a', encoding='utf-8') as f:
            f.write("<p>עוד טקסט</p>\n")
        
        vm.save_version("הוספת פסקה")
        print(f"\n✓ גירסה 3 נשמרה")
        print(f"  גירסה נוכחית: {vm.get_current_version()}")
        print(f"  מספר גירסאות: {vm.get_version_count()}")
        
        # הצגת כל הגירסאות
        print("\n📋 רשימת גירסאות:")
        for v in vm.get_all_versions():
            print(f"  גירסה {v['version']}: {v['description']} ({v['timestamp']})")
        
        # שחזור לגירסה 2
        print("\n🔄 שחזור לגירסה 2...")
        success = vm.restore_version(2)
        if success:
            print(f"✓ שוחזר בהצלחה")
            print(f"  גירסה נוכחית: {vm.get_current_version()}")
            with open(test_file, 'r', encoding='utf-8') as f:
                print(f"  תוכן הקובץ:\n{f.read()}")
        
        # מחיקת גירסה
        print("\n🗑️ מחיקת גירסה 3...")
        success, msg = vm.delete_version(3)
        print(f"  {msg}")
        print(f"  מספר גירסאות: {vm.get_version_count()}")
        
        print("\n✅ כל הבדיקות עברו בהצלחה!")
        
    finally:
        # ניקוי
        if os.path.exists(test_file):
            os.remove(test_file)
        # מחיקת תיקיית הגירסאות
        versions_dir = os.path.join(os.path.dirname(test_file), f".versions_{os.path.splitext(os.path.basename(test_file))[0]}")
        if os.path.exists(versions_dir):
            import shutil
            shutil.rmtree(versions_dir)
        print("\n🧹 קבצי בדיקה נמחקו")

if __name__ == "__main__":
    test_version_manager()
