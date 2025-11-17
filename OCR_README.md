# מדריך שימוש בכלי OCR

## התקנה

להתקנת הספריות הנדרשות, הרץ:

```bash
pip install google-genai PyPDF2 python-dotenv
```

**שים לב:** משתמשים ב-`google-genai` (הספרייה המתקדמת) ולא ב-`google-generativeai`

## הגדרת API Key

1. לחץ על אייקון ההגדרות ⚙️ בכלי OCR
2. קבל API Key מ-Google AI Studio: https://aistudio.google.com/apikey
3. הזן את ה-API Key בשדה המתאים
4. בחר מודל (ברירת מחדל: gemini-2.5-pro)
5. לחץ "שמור"

ה-API Key יישמר בקובץ `.env` במחשב שלך ויישאר פרטי.

### מודלים זמינים (Free Tier):
- **gemini-2.5-pro** - איכות גבוהה (2 RPM, 50 RPD) - המתן 30s בין chunks
- **gemini-2.5-flash** - מהיר (10 RPM, 250 RPD) - המתן 6s בין chunks ⭐ מומלץ
- **gemini-1.5-pro** - גרסה קודמת (15 RPM)
- **gemini-1.5-flash** - גרסה קודמת (15 RPM)

## שימוש

### הפעלת OCR
1. בחר קובץ PDF
2. לחץ "הפעל OCR עם Gemini"
3. המערכת תעבד את הקובץ בחלקים (chunks)
4. בסיום תופיע שאלה: "איפה לפתוח את הקובץ?"
   - **פתח באפליקציה** - טוען את הקובץ ישירות לעורך
   - **פתח בנוטפד** - פותח בעורך חיצוני
   - **ביטול** - רק שומר את הקובץ

**הגדרות מתקדמות:**
- **מודל**: בחר בין מודלים שונים (2.5-flash מומלץ ל-Free Tier)
- **עמודים לכל chunk**: כמה עמודים לעבד בכל פעם (ברירת מחדל: 5)
- **המתנה בין chunks**: זמן המתנה בשניות (ברירת מחדל: 35)
  - **2.5-pro**: מינימום 30 שניות (2 RPM)
  - **2.5-flash**: מינימום 6 שניות (10 RPM)
- **פרומפט מותאם**: ערוך את ההוראות למודל לפי הצורך

## הפרומפט המוגדר

הפרומפט ברירת המחדל מותאם לספרים עבריים (באנגלית למודל):

```
You have a PDF document in front of you. Write the exact content of the document, do not add anything from yourself.

Important instructions:
- Do NOT include headers (page headers)
- Do NOT include footnotes
- Only the main text content of the document
- Analyze the document structure yourself and determine if it has one column or two columns
- If two columns: read the right column first, then the left column
- If you are uncertain about a specific word, underline it like this: _word_
- Do NOT add line breaks (Enter) within paragraphs - only use spaces
- Add line breaks ONLY at the end of paragraphs/sections
- Preserve the original punctuation and structure
```

**תכונות מיוחדות:**
- המודל מנתח בעצמו אם הקובץ הוא טור אחד או שניים
- מילים לא ברורות מסומנות עם קו תחתון: _מילה_
- שמירה על מבנה הטקסט המקורי

ניתן לערוך את הפרומפט בהגדרות לפי הצורך.

## טיפים

- **Free Tier מגבלות**: המערכת מתאימה אוטומטית את זמן ההמתנה לפי המודל
- **שגיאה 429**: אם קיבלת "Too Many Requests":
  - **2.5-pro**: הגדל ל-40+ שניות
  - **2.5-flash**: הגדל ל-10+ שניות
  - או המתן 1-2 דקות ונסה שוב
- **ניסיון חוזר אוטומטי**: המערכת מנסה 3 פעמים עם המתנה מוגברת
- **דיוק**: שני המודלים מצוינים לזיהוי תווים עבריים
- **מומלץ ל-Free Tier**: gemini-2.5-flash (מהיר יותר, פחות המתנה)

### מעקב אחר עלויות והשימוש החודשי 📊

**תצוגה קבועה:**
- **חודש זה**: סך כל ה-tokens והעלות שנצרכו החודש
- הנתונים נשמרים במחשב בקובץ `gemini_usage.json`
- מתאפסים אוטומטית בתחילת כל חודש

**במהלך OCR:**
- מציג tokens שנצרכו בסשן הנוכחי
- מחשב עלות בזמן אמת
- מעדכן את הסטטיסטיקה החודשית

**מחירון (נכון ל-2025):**
- gemini-2.5-pro: $1.25/1M input, $5/1M output
- gemini-2.5-flash: $0.075/1M input, $0.30/1M output

**איפוס ידני:**
- בהגדרות יש כפתור "אפס נתוני שימוש חודשיים"
- שימושי אם רוצה להתחיל מחדש

**חינמי:** Google מספקת מכסה חינמית נדיבה - בדוק ב-AI Studio

## פתרון בעיות

**"חסרות ספריות"**
```bash
pip install google-genai PyPDF2 python-dotenv
```

**"אנא הגדר API Key"**
- לחץ על ההגדרות והזן API Key תקף

**"שגיאת SSL"**
- המערכת מטפלת בזה אוטומטית, אם עדיין יש בעיה נסה להריץ מחדש

**שגיאה 429 / RESOURCE_EXHAUSTED**

זה אומר שחרגת ממכסת ה-API. יש שתי סיבות אפשריות:

1. **חרגת ממגבלת RPD (בקשות ליום):**
   - gemini-2.5-pro: 50 בקשות ליום
   - gemini-2.5-flash: 250 בקשות ליום
   - **פתרון:** המתן עד חצות Pacific Time (08:00 בבוקר שעון ישראל)
   - או שנה ל-gemini-2.5-flash

2. **חרגת ממגבלת RPM (בקשות לדקה):**
   - gemini-2.5-pro: 2 בקשות לדקה
   - gemini-2.5-flash: 10 בקשות לדקה
   - **פתרון:** הגדל את זמן ההמתנה בהגדרות

**בדוק את השימוש שלך:** https://aistudio.google.com/usage?tab=rate-limit
