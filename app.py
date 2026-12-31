from flask import Flask, jsonify, request, render_template
from nlp_engine import get_response
from flask_cors import CORS
from datetime import datetime
import random
import sqlite3
import os

memory = {}

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abamela_ads.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            image_data TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

def init_users_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_users_db()

@app.route("/api/register", methods=["POST"])
def register_user():
    data = request.get_json(force=True)
    full_name = (data.get("full_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    password = (data.get("password") or "").strip()

    if not full_name or not phone or not password:
        return jsonify({"status": "error", "message": "እባክዎ ስም፣ ስልክ ቁጥር እና የይለፍ ቃል ይሙሉ!"}), 400

    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (full_name, phone, password, created_at) VALUES (?, ?, ?, ?)",
            (full_name, phone, password, datetime.now().strftime("%Y-%m-%d %H:%M"))
        )
        conn.commit()
        conn.close()
        return jsonify({"status": "ok", "message": f"እንኳን ደህና መጡ {full_name}! ምዝገባዎ በተሳካ ሁኔታ ተጠናቋል።"})
    except sqlite3.IntegrityError:
        return jsonify({"status": "error", "message": "ይህ ስልክ ቁጥር ቀድሞ ተመዝግቧል! እባክዎ Login ይጠቀሙ።"}), 400

@app.route("/api/login", methods=["POST"])
def login_user():
    data = request.get_json(force=True)
    phone = (data.get("phone") or "").strip()
    password = (data.get("password") or "").strip()

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT full_name FROM users WHERE phone = ? AND password = ?", (phone, password))
    user = c.fetchone()
    conn.close()

    if user:
        return jsonify({"status": "ok", "full_name": user[0], "message": f"ሰላም {user[0]}! ወደ AbaMelaAI በተሳካ ሁኔታ ገብተዋል።"})
    return jsonify({"status": "error", "message": "ስልክ ቁጥር ወይም የይለፍ ቃል ተሳስቷል!"}), 401

@app.route("/")
def home():
    return render_template("dashboard.html")

@app.route("/api/live-data")
def live_data():
    return jsonify({
        "time": datetime.now().strftime("%H:%M:%S"),
        "users": random.randint(1, 10)
    })

@app.route("/api/ads", methods=["GET", "POST"])
def handle_ads():
    if request.method == "POST":
        data = request.get_json(force=True)
        title = (data.get("title") or "").strip()
        desc = (data.get("description") or "").strip()
        image_data = data.get("image_data") or ""

        if not title or not desc:
            return jsonify({"status": "error", "message": "Title and description required"}), 400

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "INSERT INTO ads (title, description, image_data, created_at) VALUES (?, ?, ?, ?)",
            (title, desc, image_data, created_at)
        )
        ad_id = c.lastrowid
        conn.commit()
        conn.close()

        return jsonify({
            "status": "ok",
            "ad": {
                "id": ad_id,
                "title": title,
                "description": desc,
                "image_data": image_data,
                "created_at": created_at
            }
        })

    # GET: ሁሉንም የተቀመጡ ማስታወቂያዎች ያወጣል
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, title, description, image_data, created_at FROM ads ORDER BY id DESC LIMIT 30")
    rows = c.fetchall()
    conn.close()

    ads_list = []
    for r in rows:
        ads_list.append({
            "id": r[0],
            "title": r[1],
            "description": r[2],
            "image_data": r[3],
            "created_at": r[4]
        })
    return jsonify({"ads": ads_list})

@app.route("/api/ai", methods=["POST"])
def ai():
    data = request.get_json(force=True)

    lang = data.get("lang", "am-ET")

    print("DATA =", data)

    text = data.get("message") or data.get("text", "")
    text = text.strip().lower()
    memory["last_message"] = text

    print("TEXT =", repr(text))

    responses = {
        "hello": "Hello 👋",
        "hi": "Hi there 👋",
        "ሰላም": "ሰላም ነው 😊",
        "ሰላም ነው": "ሰላም ነው 😊",
        "ማነህ": "እኔ የ AbaMela AI ረዳት ነኝ 🤖",
        "አንተ ማነህ": "እኔ የ AbaMela AI ረዳት ነኝ 🤖",
        "what is ai": "AI means Artificial Intelligence 🤖",
        "who are you": "I am your AI assistant 🤖",
        "what is my name": "I don't know your name yet 😊",
        "who is my name": "I don't know your name yet 😊",
        "who i am": "You are my user 😊",
        "thanks": "You're welcome 😊",
        "thank you": "You're welcome 😊",
        "bye": "Goodbye 👋",
        "good morning": "Good morning ☀️",
        "good night": "Good night 🌙",
        "አመሰግናለሁ": "እንኳን ደስ አለኝ 😊",
        "አመሰግናለው": "እንኳን ደስ አለኝ 😊",
        "ደህና ሁን": "ደህና ሁን 👋",
        "እንደምን አደርክ": "ደህና አድሬያለሁ 😊",
        "እንደምን ዋልክ": "ደህና ውዬያለሁ 😊",
        "good afternoon": "Good afternoon 🌞",
        "good evening": "Good evening 🌆",
        "how are you": "I'm fine, thank you 😊",
        "how are you doing": "I'm doing great 😊",
        "welcome": "Welcome 😊",
        "እንዴት ነህ": "ደህና ነኝ 😊",
        "ደህና ነህ": "አዎ ደህና ነኝ 😊",
        "እንኳን ደህና መጣህ": "አመሰግናለሁ 😊",
        "እንኳን ደህና መጣችሁ": "እንኳን ደህና መጣችሁ 😊",
        "ደህና አደር": "መልካም እንቅልፍ 🌙",
        "time": "Current time feature is coming soon ⏰",
        "what time is it": "Current time feature is coming soon ⏰",
        "date": "Current date feature is coming soon 📅",
        "today": "Today feature is coming soon 📅",
        "ሰዓቱ ስንት ነው": "የሰዓት ባህሪ በቅርቡ ይጨመራል ⏰",
        "ዛሬ ቀኑ ስንት ነው": "የቀን ባህሪ በቅርቡ ይጨመራል 📅",
        "ዛሬ ምን ቀን ነው": "የቀን ባህሪ በቅርቡ ይጨመራል 📅",
        "what can you do": "I can chat, answer questions, and help you 😊",
        "help": "Ask me anything. I'll do my best 🤖",
        "about": "I am AbaMela AI Assistant 🤖",
        "version": "AbaMela AI V6 🚀",
        "ምን ትችላለህ": "ጥያቄዎችን እመልሳለሁ፣ እረዳሃለሁ 😊",
        "እርዳኝ": "ምን እንደምትፈልግ ጻፍ 😊",
        "ስለ አባ መላ": "እኔ AbaMela AI ረዳት ነኝ 🤖",
        "ስሪት": "AbaMela AI Version 6 🚀",
        "goodbye": "See you later 👋",
        "see you": "See you again 😊",
        "welcome back": "Welcome back 😊",
        "nice": "Thank you 😊",
        "እስከ ማግኘት": "ደህና ሁን 👋",
        "እንኳን በደህና መጣህ": "አመሰግናለሁ 😊",
        "ጥሩ ነው": "ደስ ብሎኛል 😊",
        "በጣም ጥሩ": "አመሰግናለሁ 🌹",
        "yes": "Great 😊",
        "no": "Okay 👍",
        "ok": "Okay 😊",
        "okay": "Okay 😊",
        "አዎ": "ጥሩ 😊",
        "አይ": "እሺ 👍",
        "እሺ": "እሺ 😊",
        "እሺ አባ መላ": "እሺ 😊🌹",
    }

    # STEP 5 — Simple Memory 🧠
    if text.startswith("my name is "):
        name = text.replace("my name is ", "", 1).strip()
        if name:
            memory["name"] = name
            return jsonify({"response": f"Nice to meet you, {name} 😊"})

    elif "what is my name" in text:
        if "name" in memory:
            return jsonify({"response": f"Your name is {memory['name']} 😊"})
        else:
            return jsonify({"response": "I don't know your name yet 😊"})
    
    # STEP 6 — Context Memory 🧠
    if text.startswith("i like "):
        item = text.replace("i like ", "", 1).strip()
        if item:
            memory["favorite"] = item
            return jsonify({"response": f"Nice! I remember that you like {item} 😊"})

    elif "what do i like" in text:
        if "favorite" in memory:
            return jsonify({"response": f"You like {memory['favorite']} 😊"})
        else:
            return jsonify({"response": "I don't know what you like yet 😊"})
                
    if "hello" in text:
        return jsonify({"response": "Hello 👋"})
    elif "hi" in text:
        return jsonify({"response": "Hi there 👋"})
    elif "ሰላም" in text:
        return jsonify({"response": "ሰላም ነው 😊"})

    elif text == "ai" or "what is ai" in text or "ai ምንድን ነው" in text:
        return jsonify({"response": "AI means Artificial Intelligence 🤖 (ሰው ሠራሽ አስተውሎት ማለት ነው)።"})

    elif "ማነህ" in text or "አንተ ማነህ" in text or "ማንህ" in text:
        return jsonify({"response": "እኔ የ AbaMela AI ረዳት ነኝ 🤖"})

    elif "እኔ ማነኝ" in text or "እኔ ማን ነኝ" in text or "ረሻድ" in text or "reshad" in text or "አቡ ንዕማ" in text or "abu naema" in text or "ሬንቮ" in text:
        return jsonify({"response": "እርስዎ ኢንጂነር ረሻድ አህመድ በሽር (አቡ ንዕማ / ሬንቮ) ነዎት! ከአዲስ አበባ ዩኒቨርሲቲ በኬሚስትሪ እና በሲቪል ኢንጂነሪንግ የተመረቁ፣ የAbaMelaAI እና የRainbow AI Solutions LLC መሥራችና ባለቤት ነዎት። 🌟"})
            
    elif "ማን ሰራህ" in text or "መስራች" in text or "ባለቤት" in text or "abamela" in text or "rainbow" in text:
        return jsonify({"response": "እኔ AbaMelaAI ነኝ፤ በኢንጂነር ረሻድ አህመድ በሽር (አቡ ንዕማ) የተገነባሁ እና በRainbow AI Solutions LLC ስር የሚተዳደር ዘመናዊ የኢትዮጵያ AI ረዳት ነኝ።"})

    elif "ፕሮጀክት" in text or "ስራዎች" in text or "ሥራዎች" in text or "ልምድ" in text or "portfolio" in text or "ድርጅት" in text or "ቴሌኮም" in text or "ሳፋሪኮም" in text:
        return jsonify({"response": "🏗️ የኢንጂነር ረሻድ አህመድ በሽር ዋና ዋና ሥራዎች፦ 1) AbaMelaAI & Amharic NLP (17,000 ገጽ JSON dataset)፣ 2) GC ኮንትራክተር (መንገድ RR10-RR30፣ ድልድይ እና 30MW ዋይብ ወንዝ ግድብ ዲዛይን)፣ 3) የኢትዮ ቴሌኮም (EVD, Telebirr, POS) እና ሳፋሪኮም ፋይበር ኦፕቲክስ ፓርትነር፣ 4) የወልቂጤ ዩኒቨርሲቲ ዕቃዎች አቅርቦት፣ የከተማ መንገድ መብራት፣ CCTV እና እስከ 120 ሜትር የውሃ ቁፋሮ፣ 5) ባዮጋዝ ኃይል ማመንጫ፣ ማዕድን እና Yamma Academy ናቸው።"})

    elif "what time is it" in text or "time" in text:
        current_time = datetime.now().strftime("%H:%M:%S")
        return jsonify({"response": f"Current time is {current_time} ⏰"})

    elif "date" in text or "today" in text:
        current_date = datetime.now().strftime("%Y-%m-%d")
        return jsonify({"response": f"Today's date is {current_date} 📅"})

    elif "ሰዓቱ ስንት ነው" in text:
        current_time = datetime.now().strftime("%H:%M:%S")
        return jsonify({"response": f"አሁን ሰዓቱ {current_time} ነው ⏰"})

    elif "ዛሬ ቀኑ ስንት ነው" in text or "ዛሬ ምን ቀን ነው" in text:
        current_date = datetime.now().strftime("%Y-%m-%d")
        return jsonify({"response": f"ዛሬ ቀኑ {current_date} ነው 📅"})

    # 1. ለApp More ቁልፎች እና ለገበያ ትስስር ፈጣን ብልህ መልሶች
    
    if "ባህላዊ" in text or "ገበጣ" in text or "ገና" in text:
        return jsonify({"response": "🏑 የባህል ጥያቄና መልስ፦ በኢትዮጵያ ባህላዊ የገና ጨዋታ ወቅት የምትመታው ድብልብል እንጨት ወይም ኳስ ምን ትባላለች? (መልስ፦ ኧሩር! ለቀጣይ ጥያቄ 'ቀጣይ ጥያቄ' ይበሉ)።"})

    elif "ሎጂክ" in text or "እንቆቅልሽ" in text or "ሂሳብ" in text:
        return jsonify({"response": "🧠 የሎጂክ እንቆቅልሽ፦ አንድ ገበሬ 17 በጎች ነበሩት፤ ከ9 በስተቀር ሁሉም ሞቱ። ስንት በጎች ቀሩት? (መልስ፦ 9 በጎች! ሌላ እንቆቅልሽ ከፈለጉ 'ሌላ እንቆቅልሽ' ይበሉ)።"})

    elif "ፈጠራ" in text or "ቴክኖሎጂ ችሎታ" in text:
        return jsonify({"response": "🚀 የቴክኖሎጂ ፈጠራ ጨዋታ፦ የራስዎን ሮቦት ወይም AI አፕ ቢሠሩ ለወልቂጤ ወይም ለኢትዮጵያ ምን ችግር እንዲፈታ ያደርጉታል? ሐሳብዎን ይንገሩኝና አብረን እንገንባው!"})

    elif "ወልቂጤ" in text or "ገበያ ማዕከላት" in text:
        return jsonify({"response": "🗺️ የወልቂጤ እና የአዲስ አበባ ዋና ዋና የገበያ ማዕከላት፦ በወልቂጤ (መናኸሪያ አካባቢ፣ ፒያሳ እና 01 ቀበሌ የእህልና የሸቀጥ ገበያዎች)፤ በአዲስ አበባ (መርካቶ፣ እህል በረንዳ እና ሾላ ገበያ) ናቸው።"})

    if "ጤፍ" in text or "ስንዴ" in text or "በቆሎ" in text or "እህል" in text:
        return jsonify({"response": "🌾 የዕለቱ የእህል ገበያ መረጃ፦ ጤፍ፣ ስንዴ እና በቆሎ በየሰዓቱ ከሽያጭ ማዕከላት ይዘመናሉ። ትክክለኛ የአካባቢዎን የኩንታል ዋጋ ለማወቅ ከተማዎን ይጥቀሱ።"})

    elif "ቡና" in text:
        return jsonify({"response": "☕ የቡና ገበያ መረጃ፦ የኢትዮጵያ ቡና በዕለቱ የምርት ገበያ (ECX) እና በአካባቢ ገበያ ተመን መሠረት ይሸጣል።"})

    elif "ሲሚንቶ" in text or "ብረት" in text or "ግንባታ" in text:
        return jsonify({"response": "🏗️ የግንባታ ዕቃዎች ገበያ፦ የሲሚንቶ እና የብረት ዋጋ እንደ ፋብሪካው እና ትራንስፖርት ርቀት ይለያያል።"})

    elif "ዘይት" in text or "ስኳር" in text or "ሸቀጥ" in text:
        return jsonify({"response": "🛢️ የመሠረታዊ ሸቀጦች ዋጋ፦ የምግብ ዘይት እና ስኳር በመደበኛ የገበያ ተመን እየተሰራጩ ነው።"})

    elif "latitude" in text or "longitude" in text or "ያለሁበት ቦታ" in text:
        return jsonify({"response": "📍 የመገኛ ቦታዎ (GPS) በተሳካ ሁኔታ ተነቧል! በዚህ አካባቢ ያሉ የንግድ ማዕከላትን እና የገበያ ቦታዎችን ለመፈለግ ዝግጁ ነኝ።"})

    elif "python" in text or "flask" in text or "html" in text or "android" in text or "ኮድ" in text:
        return jsonify({"response": "💻 የኮዲንግ ረዳት፦ የPython/Flask፣ HTML/JS ወይም Android APK ኮድዎን እዚህ ይላኩልኝ፤ ስህተቱን አርሜ ወይም አዲስ ኮድ ጽፌ እረዳዎታለሁ።"})

    elif "telegram" in text or "facebook" in text or "tiktok" in text or "ማስታወቂያ" in text:
        return jsonify({"response": "📣 የማህበራዊ ሚዲያ ማስታወቂያ ናሙና፦ ልዩ ቅናሽ! ጥራት ያላቸውን ምርቶች በተመጣጣኝ ዋጋ ከእኛ ዘንድ ያግኙ። ዛሬውኑ ይዘዙን!"})

    elif "ምስል" in text or ".jpg" in text or ".png" in text:
        return jsonify({"response": "🖼️ ምስልዎ በተሳካ ሁኔታ ደርሶኛል! ምስሉን በማስታወቂያ ላይ መለጠፍ ወይም ስለ ምርቱ መግለጫ ማዘጋጀት ይችላሉ።"})

    elif "አጠቃቀም" in text or "ዋና ዋና አገልግሎቶች" in text:
        return jsonify({"response": "📚 የAbaMelaAI ዋና ዋና አገልግሎቶች፦ በድምፅና በጽሑፍ መወያየት፣ የዕለቱን የገበያ ዋጋ መከታተል፣ GPS አካባቢ መፈለግ፣ የኮዲንግ እርዳታ ማግኘት እና ማስታወቂያ መለጠፍ ናቸው።"})

    elif "ማስታወቂያ መለጠፍ" in text:
        return jsonify({"response": "📢 ማስታወቂያ ለመለጠፍ፦ '☰ App More' የሚለውን ነክተው '📢 Advertising' ይምረጡ፤ ከዚያ የምርትዎን ርዕስ፣ መግለጫ እና ፎቶ አስገብተው ያስቀምጡ።"})

    elif "የድምፅ መቀበያ" in text or "voice input" in text:
        return jsonify({"response": "🎤 የድምፅ መቀበያ (Voice Input) ለመጠቀም፦ ከመጻፊያው ሳጥን ጎን ያለውን የማይክሮፎን ምልክት (🎤) ነክተው በአማርኛ ወይም በእንግሊዝኛ ይናገሩ፤ ወዲያውኑ ወደ ጽሑፍ ይቀይረዋል።"})

    elif "ደህንነት" in text or "መለያ" in text:
        return jsonify({"response": "🔐 የመለያ (Account) ደህንነት፦ የይለፍ ቃልዎን (Password) በሚስጥር በመያዝ እና በተረጋገጠ መሣሪያ ብቻ በመግባት መረጃዎን መጠበቅ ይችላሉ።"})

    # 2. በዲክሽነሪ ውስጥ ካለ ይመልሳል
    if text in responses:
        return jsonify({"response": responses[text]})

    # 3. Online Dictionary ፍለጋ
    try:
        import urllib.request
        import urllib.parse
        import json

        if text.isascii() and len(text.split()) <= 2:
            dict_url = f"https://dictionaryapi.dev{urllib.parse.quote(text)}"
            req = urllib.request.urlopen(dict_url, timeout=3)
            res_data = json.loads(req.read().decode("utf-8"))
            meaning = res_data[0]["meanings"][0]["definitions"][0]["definition"]
            return jsonify({"response": f"📖 {text.capitalize()}: {meaning}"})
    except Exception:
        pass

    # 4. የOpenAI API Key በRender ላይ ከተጨመረ
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key:
        try:
            import urllib.request
            import json
            url = "https://openai.com"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {openai_key}"
            }
            payload = json.dumps({
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are AbaMela AI, a helpful Ethiopian smart assistant speaking Amharic and English."},
                    {"role": "user", "content": text}
                ]
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                ai_reply = result["choices"][0]["message"]["content"]
                return jsonify({"response": ai_reply})
        except Exception as e:
            print("OpenAI Error:", e)
    
    # 5. የመጨረሻ አማራጭ (በተመረጠው ቋንቋ መሠረት)
    if lang == "en-US":
        return jsonify({"response": f"I am AbaMela AI. Please ask a short question or choose a service from App More to get detailed information about '{text}'."})
    return jsonify({"response": f"ስለ «{text}» መረጃ በመፈለግ ላይ ነኝ። የበለጠ ዝርዝር መልስ እንድሰጥዎ ጥያቄዎን በአጭሩ ይግለጹልኝ ወይም ከ App More ሚኒዩ አንዱን አገልግሎት ይምረጡ።"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)







    
