import subprocess
import sys
from flask import Flask, render_template, jsonify
from dotenv import load_dotenv
from pymongo import MongoClient
from security import audit_log, decrypt_value

load_dotenv()
app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")
db = client.twitter_trends

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/fetch-trends', methods=['GET'])
def fetch_trends():
    audit_log("fetch_trends_requested", route="/fetch-trends")
    subprocess.run([sys.executable, 'selenium_script.py'], check=True)

    latest = db.trends.find_one(sort=[("date_time", -1)])
    if not latest:
        audit_log("fetch_trends_empty", route="/fetch-trends")
        return jsonify({"error": "No trends were stored"}), 404

    trends = decrypt_value(latest["trends"])
    ip_address = decrypt_value(latest["ip_address"])
    audit_log("fetch_trends_returned", document_id=str(latest.get("_id")))

    return jsonify({
        "trends": trends,
        "date_time": latest["date_time"].strftime('%Y-%m-%d %H:%M:%S'),
        "ip_address": ip_address
    })

if __name__ == '__main__':
    app.run(debug=os.getenv("FLASK_DEBUG", "").lower() == "true")
