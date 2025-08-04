from flask import Flask, request, render_template, redirect
import requests
import os

app = Flask(__name__)

# LINE API設定（Renderで環境変数として設定する）
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("00KCkQLhlaDFzo+UTu+/C4A49iLmHu7bbpsfW8iamonjEJ1s88/wdm7Yrou+FazbxY7719UNGh96EUMa8QbsGBf9K5rDWhJpq8XTxakXRuTM6HiJDSmERbIWfyfRMfscXJPcRyTL6YyGNZxqkYSAQdB04t89/1/w1cDnyilFU=")
LINE_REPLY_URL = "https://api.line.me/v2/bot/message/reply"
LINE_PUSH_URL = "https://api.line.me/v2/bot/message/push"

# 参加者の進行状況を保存（シンプルな辞書で管理）
users = {}
pending_images = []  # [(user_id, image_url, reply_token)]

# LINEメッセージ送信関数
def push_message(user_id, message):
    headers = {"Authorization": "Bearer " + LINE_CHANNEL_ACCESS_TOKEN, "Content-Type": "application/json"}
    data = {
        "to": user_id,
        "messages": [{"type": "text", "text": message}]
    }
    requests.post(LINE_PUSH_URL, headers=headers, json=data)

def push_image(user_id, "https://nazotoki-bot-3.onrender.com/static/problems/q1.jpg"):
    headers = {"Authorization": "Bearer " + LINE_CHANNEL_ACCESS_TOKEN, "Content-Type": "application/json"}
    data = {
        "to": user_id,
        "messages": [{"type": "image", "originalContentUrl": image_url, "previewImageUrl": image_url}]
    }
    requests.post(LINE_PUSH_URL, headers=headers, json=data)

# LINE Webhook
@app.route("/callback", methods=["POST"])
def callback():
    body = request.json
    events = body.get("events", [])
    for event in events:
        user_id = event["source"]["userId"]
        reply_token = event["replyToken"]
        msg_type = event["message"]["type"]

        # スタートで第1問を送信
        if msg_type == "text":
            text = event["message"]["text"]
            if text == "スタート":
                users[user_id] = "q1"
                push_image(user_id, "https://YOUR_RENDER_URL/static/problems/q1.jpg")

        # 画像解答を受信
        elif msg_type == "image":
            image_url = f"https://api-data.line.me/v2/bot/message/{event['message']['id']}/content"
            pending_images.append((user_id, image_url, reply_token))

    return "OK"

# 主催者用フォーム
@app.route("/judge", methods=["GET", "POST"])
def judge():
    if request.method == "POST":
        user_id = request.form["user_id"]
        result = request.form["result"]
        push_message(user_id, f"判定結果: {result}")
        return redirect("/judge")
    return render_template("judge.html", images=pending_images)
