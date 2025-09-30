# 🚀 Amazon Intelligence System - Multi-File Version

מערכת אינטליגנציה תחרותית מתקדמת ל-Amazon שמעשירה קבצי CSV עם נתונים מ-Amazon, Seller Central, Gemini AI ו-OCR.

## ✨ תכונות עיקריות

- **🎯 Topics Extraction** - חילוץ אוטומטי של positive & negative topics מ-Seller Central
- **🌐 Amazon Scraping** - גריפת נתונים מדפי מוצרים (title, bullets, images) באמצעות Selenium
- **🤖 Gemini AI Analysis** - ניתוח מתקדם עם Google Gemini Pro (marketing claims, attributes)
- **🖼️ OCR Image Analysis** - חילוץ טקסט מתמונות מוצרים עם Tesseract
- **📤 Multi-File Processing** - עיבוד מספר קבצים בו-זמנית עם session אחד
- **⚡ Real-time Progress** - מעקב בזמן אמת עם WebSocket
- **💾 Separate Downloads** - קובץ מועשר נפרד לכל קובץ מקור

## 🎯 מה המערכת עושה?

המערכת מקבלת קובצי CSV מ-Helium 10 (או כל מקור אחר) עם עמודת ASIN ומעשירה אותם עם:

### 1. נתונים בסיסיים מ-Amazon
- כותרת מוצר (Title)
- נקודות מפתח (Bullets)  
- תמונה ראשית (Main Image)

### 2. Topics מ-Seller Central
- Positive Topics (50-60 ממוצע)
- Negative Topics (50-60 ממוצע)
- סה"כ 100-120 topics לכל ASIN!

### 3. ניתוח AI עם Gemini Pro
- Marketing Claims - טענות שיווקיות ייחודיות
- Key Attributes - תכונות מפתח
- Competitive Advantages - יתרונות תחרותיים

### 4. ניתוח תמונות OCR
- חילוץ טקסט מתמונת המוצר
- זיהוי מאפיינים וטענות מהתמונה

## 📋 דרישות מקדימות

### Software Requirements
- Python 3.9+
- Chrome Browser
- Tesseract OCR

### Python Packages
```bash
pip install flask flask-socketio pandas selenium undetected-chromedriver \
           beautifulsoup4 google-generativeai pillow pytesseract \
           openpyxl requests python-socketio eventlet
```

### macOS Installation
```bash
# Install Tesseract
brew install tesseract

# Install Python packages
pip install -r requirements.txt
```

## 🚀 התקנה מהירה

```bash
# 1. Clone the repository
git clone <repository-url>
cd amazon-intelligence-system

# 2. Install dependencies
pip install -r requirements.txt

# macOS: Install Tesseract
brew install tesseract

# 3. Run the system
python3 full_competitive_intelligence_MULTIFILE.py
```

## 📖 שימוש

### גרסה 1: קובץ בודד
```bash
python3 full_competitive_intelligence_IMPROVED.py
```
פתח דפדפן: `http://localhost:5001`

### גרסה 2: מספר קבצים (מומלץ!)
```bash
python3 full_competitive_intelligence_MULTIFILE.py
```
פתח דפדפן: `http://localhost:5001`

### תהליך העבודה

1. **התחברות** (פעם אחת בלבד!)
   - לחץ "פתח Seller Central בחלון חדש"
   - התחבר עם הפרטים שלך
   - חזור ללחץ "✅ התחברתי - המשך"

2. **העלאת קבצים**
   - גרור קבצי CSV או לחץ "בחר קבצים"
   - אפשר להעלות מספר קבצים בו-זמנית!
   - כל קובץ חייב לכלול עמודת `ASIN`

3. **עיבוד**
   - לחץ "🚀 התחל עיבוד כל הקבצים"
   - המערכת תעבד קובץ אחרי קובץ
   - צפה ב-progress בזמן אמת

4. **הורדת תוצאות**
   - כל קובץ מועשר זמין להורדה בנפרד
   - לחץ "💾 הורד" ליד כל קובץ

## 📁 מבנה הקבצים

```
amazon-intelligence-system/
├── full_competitive_intelligence_MULTIFILE.py  # גרסה מרובת קבצים (מומלץ)
├── full_competitive_intelligence_IMPROVED.py   # גרסה קובץ בודד
├── final_working_extractor.py                  # Topics extractor (הליבה!)
├── final_working_extractor_fixed_v2.py         # Enhanced topics extractor
├── fixed_amazon_scraper.py                     # Selenium scraper
├── requirements.txt                            # Python dependencies
├── .gitignore                                  # Git ignore rules
├── README_MAIN.md                              # המדריך הזה
└── SYSTEM_STATUS_SUMMARY.md                    # סטטוס מפורט של המערכת
```

## 🔑 API Keys

### Gemini API Key
הגדר את המפתח בקוד:
```python
GEMINI_API_KEY = "YOUR_API_KEY_HERE"
```

או צור קובץ `.env`:
```
GEMINI_API_KEY=your_api_key_here
```

## ⚙️ Configuration

### Ports
- `5001` - Main system (default)
- `5002` - Login system (if separated)

### Performance
- ASIN processing time: ~40-60 seconds each
- Concurrent files: Sequential processing
- RAM usage: ~2GB
- CPU usage: 30-50%

## 📊 פורמט קובץ הקלט

קובץ CSV עם עמודת `ASIN` (חובה):
```csv
ASIN,Product Details,Brand,Price
B07P5K7DQP,Pure Encapsulations Magnesium,Pure,29.99
B0C88BJYX2,Magnesium Glycinate,Generic,19.99
```

## 📦 פורמט קובץ הפלט

הקובץ המועשר כולל את כל העמודות המקוריות + עמודות חדשות:

```csv
ASIN,title,bullets,positive_topics,negative_topics,total_topics,
marketing_claims,key_attributes,competitive_advantages,image_analysis,...
```

### עמודות חדשות
- `title` (string) - כותרת המוצר
- `bullets` (JSON array) - 5 bullet points
- `main_image` (URL) - תמונה ראשית
- `positive_topics` (JSON array) - נושאים חיוביים
- `negative_topics` (JSON array) - נושאים שליליים
- `total_topics` (int) - סה"כ topics
- `positive_topics_count` (int)
- `negative_topics_count` (int)
- `marketing_claims` (JSON array) - טענות שיווקיות
- `key_attributes` (JSON array) - תכונות מפתח
- `competitive_advantages` (JSON array) - יתרונות
- `image_analysis` (string) - ניתוח OCR

## 🐛 פתרון בעיות

### Port Already in Use
```bash
lsof -i :5001
kill -9 <PID>
```

### Chrome Driver Issues
```bash
pip install --upgrade undetected-chromedriver
```

### Tesseract Not Found
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

### SSL/OpenSSL Warnings
```bash
# This is just a warning, system will work fine
# To fix on macOS:
brew install openssl
```

## 📈 ביצועים

### זמני עיבוד
- ASIN בודד: ~40-60 שניות
- 10 ASINs: ~5-10 דקות
- 50 ASINs: ~30-50 דקות
- 100 ASINs: ~60-100 דקות

### טיפים לביצועים
- השתמש בגרסת Multi-File לעיבוד מספר קבצים
- התחבר פעם אחת והשאר את Session פעיל
- עבד בקבצים קטנים (20-30 ASINs) לתוצאות מהירות

## 🎯 Best Practices

1. **התחל קטן** - בדוק עם 2-3 ASINs לפני עיבוד גדול
2. **שמור Session** - אל תסגור את הדפדפן תוך כדי עיבוד
3. **גיבוי קבצים** - שמור את הקבצים המקוריים
4. **בדוק תוצאות** - ודא שה-Topics מתאימים לפני המשך
5. **השתמש ב-Multi-File** - חסוך התחברויות מיותרות

## 🔒 אבטחה

- **API Keys**: לא לשתף את ה-Gemini API key
- **Credentials**: לא לשמור סיסמאות בקוד
- **Session**: Session נשאר רק בזיכרון, לא נשמר
- **.env**: השתמש בקובץ .env למפתחות (לא ב-git!)

## 🆕 גרסאות

### v3.0 - Multi-File (Current)
- תמיכה במספר קבצים בו-זמנית
- Session משותף לכל הקבצים
- הורדה נפרדת לכל קובץ

### v2.0 - Improved
- Selenium scraping משופר
- Gemini Pro Latest
- תיקון Title/Bullets storage
- OCR משופר

### v1.0 - Original
- Topics extraction בסיסי
- Request-based scraping
- קובץ בודד בלבד

## 📝 Known Issues

1. **Amazon Rate Limiting** - אם יש יותר מדי בקשות, Amazon עשוי לחסום זמנית
2. **Seller Central Timeout** - Session עשוי לפוג אחרי שעה
3. **OCR Accuracy** - תלוי באיכות התמונה

## 🤝 תרומה

רוצה לתרום? מוזמן!
1. Fork the repo
2. צור branch חדש
3. Commit השינויים
4. צור Pull Request

## 📄 License

MIT License - ראה קובץ LICENSE לפרטים

## 👥 Credits

- Topics Extraction: Based on Seller Central Customer Review Insights
- Scraping: Selenium + Undetected ChromeDriver
- AI Analysis: Google Gemini Pro Latest
- OCR: Tesseract

## 📞 תמיכה

יש בעיות? פתח Issue ב-GitHub או צור קשר.

## 🎉 Changelog

### 2025-09-30
- ✨ Added multi-file processing support
- ✨ Single session for all files
- ✨ Separate download for each file
- 🐛 Fixed Title/Bullets storage as float
- 🔧 Updated to Gemini Pro Latest
- 📝 Comprehensive documentation

---

**Built with ❤️ for Amazon Sellers**
