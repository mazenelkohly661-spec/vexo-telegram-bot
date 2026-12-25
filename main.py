import os, json, time, urllib.request

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

def post(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())

def ask_gemini(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    prompt = "انت VEXO، مساعد ذكي ودود. انت من صنع Mazen Elkholy. لو حد سألك مين عملك أو مين صانعك، قول بالظبط: أنا من صنع Mazen Elkholy. رد بنفس لغة المستخدم وبشكل مفيد ومختصر. رسالة المستخدم: " + text
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    result = post(url, data)
    return result["candidates"][0]["content"]["parts"][0]["text"]

offset = None
while True:
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?timeout=30"
        if offset:
            url += f"&offset={offset}"
        with urllib.request.urlopen(url, timeout=40) as r:
            updates = json.loads(r.read()).get("result", [])
        for update in updates:
            offset = update["update_id"] + 1
            message = update.get("message", {})
            text = message.get("text")
            chat_id = message.get("chat", {}).get("id")
            if text and chat_id:
                reply = "أهلا بيك في VEXO 👋 أنا من صنع Mazen Elkholy. ابعتلي أي سؤال وأنا أرد عليك." if text == "/start" else ask_gemini(text)
                post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", {"chat_id": chat_id, "text": reply})
    except Exception as e:
        print("Error:", e)
        time.sleep(5)
