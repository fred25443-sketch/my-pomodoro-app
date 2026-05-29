from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
import json
import os

app = Flask(__name__, static_folder=".")

DB_FILE = "pomodoro_db.json"

# ========= 核心資料處理 =========
def load_data():
    if not os.path.exists(DB_FILE):
        return {"tasks": [], "history": []}
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"tasks": [], "history": []}

def save_data(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ========= 網頁路由 =========
@app.route("/")
def home():
    return send_from_directory(".", "index.html")

# ========= 網頁 API 節點 =========

# 1. 取得所有任務與歷史紀錄
@app.route("/api/init", methods=["GET"])
def init_app():
    return jsonify(load_data())

# 2. 新增任務 (包含預估番茄鐘)
@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = load_data()
    req = request.json
    
    new_task = {
        "id": len(data["tasks"]) + 1,
        "title": req.get("title", "未命名任務"),
        "est_pomodoros": int(req.get("est_pomodoros", 1)),
        "act_pomodoros": 0,
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data["tasks"].append(new_task)
    save_data(data)
    return jsonify({"status": "success", "task": new_task})

# 3. 更新任務狀態 (勾選完成或增加番茄數)
@app.route("/api/tasks/<int:index>", methods=["PUT"])
def update_task(index):
    data = load_data()
    if 0 <= index < len(data["tasks"]):
        req = request.json
        data["tasks"][index].update(req)
        save_data(data)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "找不到該任務"}), 404

# 4. 刪除任務
@app.route("/api/tasks/<int:index>", methods=["DELETE"])
def delete_task(index):
    data = load_data()
    if 0 <= index < len(data["tasks"]):
        data["tasks"].pop(index)
        save_data(data)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "刪除失敗"}), 404

# 5. 紀錄番茄鐘歷史
@app.route("/api/history", methods=["POST"])
def add_history():
    data = load_data()
    req = request.json
    
    history_item = {
        "task_id": req.get("task_id"),
        "task_title": req.get("task_title", "無特定任務"),
        "type": req.get("type", "WORK"),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    data["history"].append(history_item)
    save_data(data)
    return jsonify({"status": "success"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)