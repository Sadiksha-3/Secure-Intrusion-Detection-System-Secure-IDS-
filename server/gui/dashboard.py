# import tkinter as tk
# import sqlite3

# from tkinter import ttk
# from datetime import datetime
# from flask import Flask, render_template

# from alerts import load_alerts

# app = Flask(__name__)
# DB_PATH = "data/alerts.db"

# @app.route("/")
# def dashboard():
#     alerts, replay_count = load_alerts()
#     return render_template(
#         "index.html",
#         alerts=alerts,
#         replay_count=replay_count
#     )

# if __name__ == "__main__":
#     app.run(debug=True)

# # ---------- Window ----------
# root = tk.Tk()
# root.title("Secure IDS Dashboard")
# root.geometry("900x400")
# root.configure(bg="#121212")

# # ---------- Styles ----------
# style = ttk.Style()
# style.theme_use("default")

# style.configure(
#     "Treeview",
#     background="#1e1e1e",
#     foreground="white",
#     rowheight=25,
#     fieldbackground="#1e1e1e"
# )
# style.map("Treeview", background=[("selected", "#333333")])

# # ---------- Title ----------
# tk.Label(
#     root,
#     text="🛡 Secure IDS Dashboard",
#     font=("Segoe UI", 16, "bold"),
#     fg="white",
#     bg="#121212"
# ).pack(pady=10)

# info_label = tk.Label(
#     root,
#     fg="gray",
#     bg="#121212",
#     font=("Segoe UI", 10)
# )
# info_label.pack()

# # ---------- Table ----------
# columns = ("time", "ip", "type", "message")
# tree = ttk.Treeview(root, columns=columns, show="headings")

# for col in columns:
#     tree.heading(col, text=col.capitalize())
#     tree.column(col, anchor="w")

# tree.column("time", width=120)
# tree.column("ip", width=150)
# tree.column("type", width=120)
# tree.column("message", width=400)

# tree.pack(fill="both", expand=True, padx=10, pady=10)

# # ---------- Refresh ----------
# def refresh():
#     tree.delete(*tree.get_children())
#     alerts = load_alerts()

#     for alert in alerts[::-1]:
#         event = alert["event"]
#         ts = datetime.fromtimestamp(alert["timestamp"]).strftime("%H:%M:%S")
#         tree.insert("", "end", values=(
#             ts,
#             event["ip"],
#             event["type"],
#             event["message"]
#         ))

#     info_label.config(
#         text=f"Total Alerts: {len(alerts)} | Last update: {datetime.now().strftime('%H:%M:%S')}"
#     )

#     root.after(2000, refresh)

# refresh()
# root.mainloop()
# def load_alerts():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row
#     cur = conn.cursor()

#     cur.execute("SELECT * FROM alerts ORDER BY id DESC")
#     rows = cur.fetchall()

#     alerts = []
#     replay_count = 0

#     for r in rows:
#         alert = {
#             "timestamp": r["timestamp"],
#             "nonce": r["nonce"],
#             "replay": bool(r["replay"]),
#             "event": {
#                 "ip": r["ip"],
#                 "type": r["type"],
#                 "message": r["message"]
#             }
#         }
#         alerts.append(alert)

#         if r["replay"]:
#             replay_count += 1

#     conn.close()
#     return alerts, replay_count

from flask import Flask, render_template
from alerts import load_alerts

app = Flask(__name__)

@app.route("/")
def dashboard():
    alerts, replay_count = load_alerts()
    return render_template(
        "index.html",
        alerts=alerts,
        replay_count=replay_count
    )

if __name__ == "__main__":
    app.run(debug=True)
