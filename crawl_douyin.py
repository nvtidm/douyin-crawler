from playwright.sync_api import sync_playwright
import time
import re
import json
import requests


def crawl_douyin_search(search_url, scroll_count=0):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context()
        page = context.new_page()

        print(f"🔎 Truy cập: {search_url}")
        page.goto(search_url, timeout=60000)
        time.sleep(1)

        for _ in range(scroll_count):
            page.mouse.wheel(0, 5000)
            time.sleep(3)

        try:
            page.wait_for_selector('div[id^="waterfall_item_"]', timeout=10000)
        except:
            print("⚠️ Không thấy video sau khi chờ.")
            browser.close()
            return []

        results = []
        video_cards = page.query_selector_all('div[id^="waterfall_item_"]')

        for card in video_cards:
            video_id = card.get_attribute("id").replace("waterfall_item_", "")
            if not re.match(r"^\\d+$", video_id):
                continue

            video_url = f"https://www.douyin.com/video/{video_id}"

            try:
                time_element = card.query_selector("span.dO8W7uoF")
                upload_time = time_element.inner_text().strip(" ·") if time_element else "unknown"
            except:
                upload_time = "unknown"

            try:
                caption_element = card.query_selector("div.BjLsdJMi")
                caption = caption_element.inner_text().strip() if caption_element else ""
            except:
                caption = ""

            try:
                username_element = card.query_selector("span.WldPmwm5")
                username = username_element.inner_text().strip() if username_element else ""
            except:
                username = ""

            if not username:
                continue

            results.append({
                "video_id": video_id,
                "video_url": video_url,
                "upload_time": upload_time,
                "caption": caption,
                "username": username
            })

        browser.close()
        return results


# 🔍 Cấu hình
search_url = "https://www.douyin.com/search/%E6%9D%89%E6%9D%8933"
webhook_url = "https://script.google.com/macros/s/AKfycbydOseHq01p1FJs_dK0WEWXxqHpIu6nd-lrmcy_7bCjVIKoJJ0UnA2UeSauwlWBeVaO/exec"

# 🚀 Crawl và gửi
videos = crawl_douyin_search(search_url, scroll_count=0)

print(f"\n🎬 Tìm thấy {len(videos)} video có username:")
for v in videos:
    print(f"- {v['video_id']} | {v['upload_time']} | @{v['username']}")
    print(f"  {v['caption']}")
    print(f"  {v['video_url']}\n")

with open("douyin_results.json", "w", encoding="utf-8") as f:
    json.dump(videos, f, ensure_ascii=False, indent=2)
    print("📁 Đã lưu kết quả vào douyin_results.json")

try:
    response = requests.post(webhook_url, json=videos)
    print("📤 Gửi dữ liệu:", response.status_code, response.text)
except Exception as e:
    print("❌ Lỗi gửi webhook:", str(e))
