import threading
import json
import time
from queue import Queue

from detection.brute_force import BruteForceDetector
from communication.client import send_alert


class DetectionEngine:
    def __init__(self):
        self.queue = Queue()
        self.detector = BruteForceDetector()
        self.running = True

    def start(self):
        thread = threading.Thread(target=self.run)
        thread.daemon = True
        thread.start()
    

    def run(self):
        while self.running:
            event = self.queue.get()
            if event is None:
                break
            self.process(event)

    def process(self, event):
        ip = event["ip"]

        if self.detector.check(ip):
            alert_data = {
                 "timestamp": 1769877776,
  "nonce": "ceab96fd-...",
  "event": {
      "timestamp": 1769877776,
      "ip": "192.168.1.10",
      "type": "brute_force",
      "message": "Brute force attack detected from 192.168.1.10"
            }
            }
            
            # ✅ JSON exists HERE
            json_alert = json.dumps(alert_data)

            # 🔍 DEBUG (for testing only)
            print("[DEBUG] JSON ALERT:")
            print(json.dumps(alert_data, indent=2))

            print("🚨 BRUTE FORCE DETECTED FROM", ip)

            send_alert(json_alert)

        else:
            print("[FAILED LOGIN]", ip)

    def stop(self):
        self.running = False
        self.queue.put(None)



