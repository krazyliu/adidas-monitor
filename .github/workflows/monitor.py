import requests, json, re, os
from datetime import datetime

URL = "https://www.adidas.com.au/essentials-warm-up-3-stripes-track-jacket/H46100.html"
DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK")   # 从 GitHub Secrets 读取

def send_discord(msg):
    if not DISCORD_WEBHOOK:
        print("未配置 Discord Webhook")
        return
    requests.post(DISCORD_WEBHOOK, json={"content": msg})

def fetch():
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(URL, headers=headers, timeout=20)
    html = resp.text
    title = re.search(r'<title>(.*?)</title>', html).group(1) if re.search(r'<title>(.*?)</title>', html) else "商品"
    match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
    data = json.loads(match.group(1)) if match else {}
    price = data.get("offers", {}).get("price", "未知")
    if isinstance(price, (int, float)): price = f"${price:.2f}"
    stock = data.get("offers", {}).get("availability", "")
    stock = "有货" if "InStock" in stock else "缺货"
    return {"title": title, "price": price, "stock": stock}

# 存储上次状态（用文件）
try:
    with open("last.json", "r") as f:
        last = json.load(f)
except:
    last = None

current = fetch()
print(f"{datetime.now()} | {current['title']} | {current['price']} | {current['stock']}")

if last and (last["price"] != current["price"] or last["stock"] != current["stock"]):
    msg = f"**商品变化**\n{current['title']}\n价格: {last['price']} → {current['price']}\n库存: {last['stock']} → {current['stock']}\n{URL}"
    send_discord(msg)

with open("last.json", "w") as f:
    json.dump(current, f)
