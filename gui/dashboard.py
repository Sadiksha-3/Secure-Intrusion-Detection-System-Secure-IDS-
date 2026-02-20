# dashboard.py
import os
import sys
import subprocess
import threading
import time
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox, filedialog
import queue
import signal
import platform

# Configure CustomTkinter appearance
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

class SecureIDSController:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Secure IDS Controller")
        self.window.geometry("1000x650")
        self.window.minsize(1000, 650)
        
        # Set up paths with proper handling
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(self.base_dir)  # Go up one level from ids_gui
        self.ids_dir = os.path.join(self.project_root, 'secure_ids')
        
        # Create paths for server, agent, and logs
        self.server_dir = os.path.join(self.ids_dir, 'server')
        self.agent_dir = os.path.join(self.ids_dir, 'agent')
        self.logs_dir = os.path.join(self.ids_dir, 'logs')
        
        self.server_path = os.path.join(self.server_dir, 'main.py')
        self.agent_path = os.path.join(self.agent_dir, 'main.py')
        self.system_log_path = os.path.join(self.logs_dir, 'system.log')
        self.alerts_log_path = os.path.join(self.logs_dir, 'alerts.log')
        
        # Process tracking
        self.server_process = None
        self.agent_process = None
        self.running = True
        self.process_lock = threading.Lock()
        
        # Log queues for thread-safe updates
        self.system_log_queue = queue.Queue()
        self.alert_queue = queue.Queue()
        
        # Dark mode state
        self.dark_mode = False
        
        # Create necessary directories and files
        self.setup_environment()
        
        # Setup UI
        self.setup_ui()
        
        # Start log monitoring threads
        self.start_log_monitoring()
        
        # Handle window closing
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_environment(self):
        """Create necessary directories and files"""
        try:
            # Create directories
            for directory in [self.server_dir, self.agent_dir, self.logs_dir]:
                os.makedirs(directory, exist_ok=True)
            
            # Create sample server script if it doesn't exist
            if not os.path.exists(self.server_path):
                self.create_sample_server()
            
            # Create sample agent script if it doesn't exist
            if not os.path.exists(self.agent_path):
                self.create_sample_agent()
            
            # Create log files if they don't exist
            for log_file in [self.system_log_path, self.alerts_log_path]:
                if not os.path.exists(log_file):
                    with open(log_file, 'w') as f:
                        f.write(f"=== Log file created at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
                        
            print(f"Environment setup complete at: {self.ids_dir}")
            
        except Exception as e:
            messagebox.showerror("Setup Error", f"Failed to setup environment: {e}")
            
    def create_sample_server(self):
        """Create a sample server script for demonstration"""
        server_code = '''# server/main.py
import time
import random
import logging
from datetime import datetime
import os

# Setup logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'system.log')),
        logging.StreamHandler()
    ]
)

def main():
    logging.info("IDS Server starting...")
    
    try:
        while True:
            # Simulate server activities
            activities = [
                "Monitoring network traffic...",
                "Analyzing packets...",
                "Checking firewall rules...",
                "Updating signature database...",
                "Scanning for intrusions..."
            ]
            
            activity = random.choice(activities)
            logging.info(f"Server: {activity}")
            
            # Occasionally generate alerts
            if random.random() < 0.2:  # 20% chance
                alert_msg = f"⚠️ ALERT: Suspicious activity detected from IP 192.168.1.{random.randint(2,254)}"
                logging.warning(alert_msg)
                
                # Write to alerts log
                with open(os.path.join(log_dir, 'alerts.log'), 'a') as f:
                    f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {alert_msg}\\n")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        logging.info("Server shutting down...")

if __name__ == "__main__":
    main()
'''
        with open(self.server_path, 'w') as f:
            f.write(server_code)
            
    def create_sample_agent(self):
        """Create a sample agent script for demonstration"""
        agent_code = '''# agent/main.py
import time
import random
import logging
from datetime import datetime
import os
import socket

# Setup logging
log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'system.log')),
        logging.StreamHandler()
    ]
)

def main():
    hostname = socket.gethostname()
    logging.info(f"IDS Agent starting on {hostname}...")
    
    try:
        while True:
            # Simulate agent activities
            activities = [
                "Collecting system metrics...",
                "Monitoring processes...",
                "Checking file integrity...",
                "Analyzing system calls...",
                "Reporting to server..."
            ]
            
            activity = random.choice(activities)
            logging.info(f"Agent [{hostname}]: {activity}")
            
            # Simulate occasional issues
            if random.random() < 0.1:  # 10% chance
                issues = [
                    "High CPU usage detected",
                    "Memory usage spike",
                    "Suspicious process running",
                    "Failed login attempts"
                ]
                issue = random.choice(issues)
                alert_msg = f"⚠️ AGENT ALERT: {issue} on {hostname}"
                logging.warning(alert_msg)
                
                # Write to alerts log
                with open(os.path.join(log_dir, 'alerts.log'), 'a') as f:
                    f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {alert_msg}\\n")
            
            time.sleep(4)
            
    except KeyboardInterrupt:
        logging.info(f"Agent {hostname} shutting down...")

if __name__ == "__main__":
    main()
'''
        with open(self.agent_path, 'w') as f:
            f.write(agent_code)
    
    def setup_ui(self):
        """Setup the main UI layout"""
        # Configure grid weights
        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(2, weight=1)
        
        # Title
        title_frame = ctk.CTkFrame(self.window, fg_color="transparent", height=40)
        title_frame.grid(row=0, column=0, columnspan=2, padx=20, pady=(10, 0), sticky="ew")
        
        ctk.CTkLabel(
            title_frame, 
            text="🔐 Secure Intrusion Detection System Controller", 
            font=("Segoe UI", 20, "bold")
        ).pack()
        
        # Top Control Panel
        self.setup_control_panel()
        
        # System Logs Panel (Left)
        self.setup_system_logs_panel()
        
        # Alerts Panel (Right)
        self.setup_alerts_panel()
        
        # Bottom Status Bar
        self.setup_status_bar()
        
    def setup_control_panel(self):
        """Setup the top control panel with buttons and status indicators"""
        control_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        control_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        
        # Configure control frame grid
        control_frame.grid_columnconfigure(0, weight=1)
        control_frame.grid_columnconfigure(1, weight=1)
        control_frame.grid_columnconfigure(2, weight=1)
        control_frame.grid_columnconfigure(3, weight=1)
        
        # Server controls
        server_frame = ctk.CTkFrame(control_frame)
        server_frame.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(server_frame, text="🖥️ Server Control", font=("Segoe UI", 14, "bold")).pack(pady=5)
        
        button_frame = ctk.CTkFrame(server_frame, fg_color="transparent")
        button_frame.pack(pady=5)
        
        self.start_server_btn = ctk.CTkButton(
            button_frame, 
            text="▶ Start Server", 
            command=self.start_server,
            width=120,
            height=35,
            corner_radius=8,
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.start_server_btn.pack(side="left", padx=2)
        
        self.stop_server_btn = ctk.CTkButton(
            button_frame, 
            text="⏹ Stop Server", 
            command=self.stop_server,
            width=120,
            height=35,
            corner_radius=8,
            fg_color="#dc3545",
            hover_color="#c82333",
            state="disabled"
        )
        self.stop_server_btn.pack(side="left", padx=2)
        
        # Server Status
        status_frame = ctk.CTkFrame(control_frame)
        status_frame.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(status_frame, text="📊 Server Status", font=("Segoe UI", 14, "bold")).pack(pady=5)
        
        self.server_status_label = ctk.CTkLabel(
            status_frame, 
            text="● Stopped", 
            font=("Segoe UI", 14),
            text_color="#dc3545"
        )
        self.server_status_label.pack(pady=5)
        
        # Agent controls
        agent_frame = ctk.CTkFrame(control_frame)
        agent_frame.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(agent_frame, text="🤖 Agent Control", font=("Segoe UI", 14, "bold")).pack(pady=5)
        
        button_frame = ctk.CTkFrame(agent_frame, fg_color="transparent")
        button_frame.pack(pady=5)
        
        self.start_agent_btn = ctk.CTkButton(
            button_frame, 
            text="▶ Start Agent", 
            command=self.start_agent,
            width=120,
            height=35,
            corner_radius=8,
            fg_color="#28a745",
            hover_color="#218838"
        )
        self.start_agent_btn.pack(side="left", padx=2)
        
        self.stop_agent_btn = ctk.CTkButton(
            button_frame, 
            text="⏹ Stop Agent", 
            command=self.stop_agent,
            width=120,
            height=35,
            corner_radius=8,
            fg_color="#dc3545",
            hover_color="#c82333",
            state="disabled"
        )
        self.stop_agent_btn.pack(side="left", padx=2)
        
        # Agent Status
        status_frame = ctk.CTkFrame(control_frame)
        status_frame.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(status_frame, text="📊 Agent Status", font=("Segoe UI", 14, "bold")).pack(pady=5)
        
        self.agent_status_label = ctk.CTkLabel(
            status_frame, 
            text="● Stopped", 
            font=("Segoe UI", 14),
            text_color="#dc3545"
        )
        self.agent_status_label.pack(pady=5)
        
        # Additional controls row
        extra_frame = ctk.CTkFrame(self.window)
        extra_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=(5, 10), sticky="ew")
        
        extra_frame.grid_columnconfigure(0, weight=1)
        extra_frame.grid_columnconfigure(1, weight=1)
        extra_frame.grid_columnconfigure(2, weight=1)
        
        ctk.CTkButton(
            extra_frame, 
            text="🗑 Clear Logs", 
            command=self.clear_logs,
            width=120,
            height=32,
            corner_radius=8
        ).grid(row=0, column=0, padx=5, pady=5)
        
        ctk.CTkButton(
            extra_frame, 
            text="📤 Export Logs", 
            command=self.export_logs,
            width=120,
            height=32,
            corner_radius=8
        ).grid(row=0, column=1, padx=5, pady=5)
        
        self.dark_mode_btn = ctk.CTkButton(
            extra_frame, 
            text="🌙 Dark Mode", 
            command=self.toggle_dark_mode,
            width=120,
            height=32,
            corner_radius=8
        )
        self.dark_mode_btn.grid(row=0, column=2, padx=5, pady=5)
        
    def setup_system_logs_panel(self):
        """Setup the system logs panel on the left"""
        system_frame = ctk.CTkFrame(self.window)
        system_frame.grid(row=3, column=0, padx=(20, 10), pady=(0, 20), sticky="nsew")
        
        # Configure grid weights for the frame
        system_frame.grid_rowconfigure(1, weight=1)
        system_frame.grid_columnconfigure(0, weight=1)
        
        # Header with timestamp
        header_frame = ctk.CTkFrame(system_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(
            header_frame, 
            text="📋 System Logs", 
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")
        
        self.system_timestamp = ctk.CTkLabel(
            header_frame,
            text="",
            font=("Segoe UI", 10)
        )
        self.system_timestamp.pack(side="right")
        
        # Log display
        self.system_log_display = ctk.CTkTextbox(
            system_frame,
            font=("Consolas", 11),
            wrap="word"
        )
        self.system_log_display.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        
    def setup_alerts_panel(self):
        """Setup the alerts panel on the right"""
        alerts_frame = ctk.CTkFrame(self.window)
        alerts_frame.grid(row=3, column=1, padx=(10, 20), pady=(0, 20), sticky="nsew")
        
        # Configure grid weights for the frame
        alerts_frame.grid_rowconfigure(1, weight=1)
        alerts_frame.grid_columnconfigure(0, weight=1)
        
        # Header with timestamp
        header_frame = ctk.CTkFrame(alerts_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(
            header_frame, 
            text="⚠️ Alerts", 
            font=("Segoe UI", 16, "bold"),
            text_color="#dc3545"
        ).pack(side="left")
        
        self.alert_timestamp = ctk.CTkLabel(
            header_frame,
            text="",
            font=("Segoe UI", 10)
        )
        self.alert_timestamp.pack(side="right")
        
        # Alert display
        self.alert_display = ctk.CTkTextbox(
            alerts_frame,
            font=("Consolas", 11),
            wrap="word"
        )
        self.alert_display.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        
    def setup_status_bar(self):
        """Setup the bottom status bar"""
        self.status_bar = ctk.CTkFrame(self.window, height=30, fg_color="transparent")
        self.status_bar.grid(row=4, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
        
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="✓ System Ready",
            font=("Segoe UI", 10)
        )
        self.status_label.pack(side="left", padx=5)
        
        # Path info
        self.path_label = ctk.CTkLabel(
            self.status_bar,
            text=f"IDS Directory: {self.ids_dir}",
            font=("Segoe UI", 9)
        )
        self.path_label.pack(side="right", padx=5)
        
    def update_status(self, message):
        """Update the status bar message"""
        self.status_label.configure(text=f"✓ {message}")
        
    def toggle_dark_mode(self):
        """Toggle between light and dark mode"""
        if self.dark_mode:
            ctk.set_appearance_mode("light")
            self.dark_mode_btn.configure(text="🌙 Dark Mode")
            self.dark_mode = False
        else:
            ctk.set_appearance_mode("dark")
            self.dark_mode_btn.configure(text="☀️ Light Mode")
            self.dark_mode = True
            
    def check_files_exist(self):
        """Check if required files and directories exist"""
        issues = []
        
        if not os.path.exists(self.server_path):
            issues.append(f"Server script not found: {self.server_path}")
            self.create_sample_server()
            
        if not os.path.exists(self.agent_path):
            issues.append(f"Agent script not found: {self.agent_path}")
            self.create_sample_agent()
            
        if not os.path.exists(self.logs_dir):
            os.makedirs(self.logs_dir, exist_ok=True)
            
        if issues:
            messagebox.showwarning("Setup Notice", 
                                 "Some files were missing and have been created.\n"
                                 "The system is now ready to use.")
        
    def start_server(self):
        """Start the IDS server"""
        with self.process_lock:
            if self.server_process and self.server_process.poll() is None:
                messagebox.showwarning("Warning", "Server is already running")
                return
                
        try:
            # Ensure files exist
            self.check_files_exist()
            
            # Start server process
            self.server_process = subprocess.Popen(
                [sys.executable, self.server_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=self.server_dir,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            self.server_status_label.configure(text="● Running", text_color="#28a745")
            self.start_server_btn.configure(state="disabled")
            self.stop_server_btn.configure(state="normal")
            self.update_status(f"Server started at {datetime.now().strftime('%H:%M:%S')}")
            
            # Log the event
            self.log_system_event("Server started successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start server: {e}")
            
    def stop_server(self):
        """Stop the IDS server"""
        with self.process_lock:
            if self.server_process and self.server_process.poll() is None:
                try:
                    if platform.system() == "Windows":
                        self.server_process.terminate()
                    else:
                        self.server_process.terminate()
                    
                    # Wait for process to terminate
                    self.server_process.wait(timeout=5)
                    
                except subprocess.TimeoutExpired:
                    self.server_process.kill()
                    
                self.server_process = None
                
        self.server_status_label.configure(text="● Stopped", text_color="#dc3545")
        self.start_server_btn.configure(state="normal")
        self.stop_server_btn.configure(state="disabled")
        self.update_status(f"Server stopped at {datetime.now().strftime('%H:%M:%S')}")
        
        # Log the event
        self.log_system_event("Server stopped")
        
    def start_agent(self):
        """Start the IDS agent"""
        with self.process_lock:
            if self.agent_process and self.agent_process.poll() is None:
                messagebox.showwarning("Warning", "Agent is already running")
                return
                
        try:
            # Ensure files exist
            self.check_files_exist()
            
            # Start agent process
            self.agent_process = subprocess.Popen(
                [sys.executable, self.agent_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=self.agent_dir,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            self.agent_status_label.configure(text="● Running", text_color="#28a745")
            self.start_agent_btn.configure(state="disabled")
            self.stop_agent_btn.configure(state="normal")
            self.update_status(f"Agent started at {datetime.now().strftime('%H:%M:%S')}")
            
            # Log the event
            self.log_system_event("Agent started successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start agent: {e}")
            
    def stop_agent(self):
        """Stop the IDS agent"""
        with self.process_lock:
            if self.agent_process and self.agent_process.poll() is None:
                try:
                    if platform.system() == "Windows":
                        self.agent_process.terminate()
                    else:
                        self.agent_process.terminate()
                    
                    # Wait for process to terminate
                    self.agent_process.wait(timeout=5)
                    
                except subprocess.TimeoutExpired:
                    self.agent_process.kill()
                    
                self.agent_process = None
                
        self.agent_status_label.configure(text="● Stopped", text_color="#dc3545")
        self.start_agent_btn.configure(state="normal")
        self.stop_agent_btn.configure(state="disabled")
        self.update_status(f"Agent stopped at {datetime.now().strftime('%H:%M:%S')}")
        
        # Log the event
        self.log_system_event("Agent stopped")
            
    def log_system_event(self, message):
        """Log a system event to the system log file"""
        try:
            with open(self.system_log_path, 'a') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] [GUI] {message}\n")
        except:
            pass  # Silently fail if can't write to log
            
    def read_log_file(self, filepath, max_lines=200):
        """Read the last max_lines from a log file"""
        try:
            if not os.path.exists(filepath):
                return ["Log file not found"]
                
            with open(filepath, 'r') as f:
                lines = f.readlines()
                # Get last max_lines, but ensure we don't exceed list length
                start_index = max(0, len(lines) - max_lines)
                return lines[start_index:] if lines else ["Log file is empty"]
        except Exception as e:
            return [f"Error reading log: {e}"]
            
    def update_log_displays(self):
        """Update both log displays with new content"""
        try:
            # Update system logs
            system_logs = self.read_log_file(self.system_log_path)
            self.system_log_display.delete("1.0", "end")
            self.system_log_display.insert("1.0", "".join(system_logs))
            self.system_log_display.see("end")
            self.system_timestamp.configure(
                text=f"Updated: {datetime.now().strftime('%H:%M:%S')}"
            )
            
            alerts = self.read_log_file(self.alerts_log_path)
            self.alert_display.delete("1.0", "end")
            

            for line in alerts:
                if "ALERT" in line or "alert" in line:
                    self.alert_display.insert("end", line, "alert")
                else:
                    self.alert_display.insert("end", line)
            
            # Configure tag for red text
            self.alert_display.tag_config("alert", foreground="#dc3545")
            self.alert_display.see("end")
            self.alert_timestamp.configure(
                text=f"Updated: {datetime.now().strftime('%H:%M:%S')}"
            )
            
        except Exception as e:
            print(f"Error updating logs: {e}")
            
    def monitor_logs(self):
        """Background thread to monitor log files"""
        last_system_size = 0
        last_alert_size = 0
        
        while self.running:
            try:
                # Check if logs have been updated
                if os.path.exists(self.system_log_path):
                    current_system_size = os.path.getsize(self.system_log_path)
                    if current_system_size != last_system_size:
                        self.system_log_queue.put("update")
                        last_system_size = current_system_size
                
                if os.path.exists(self.alerts_log_path):
                    current_alert_size = os.path.getsize(self.alerts_log_path)
                    if current_alert_size != last_alert_size:
                        self.alert_queue.put("update")
                        last_alert_size = current_alert_size
                    
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"Monitor error: {e}")
                time.sleep(2)
                continue
                
    def process_log_updates(self):
        """Process log updates from the queue"""
        try:
            while True:
                self.system_log_queue.get_nowait()
                self.system_log_queue.task_done()
                self.update_log_displays()
        except queue.Empty:
            pass
        finally:
            if self.running:
                self.window.after(100, self.process_log_updates)
                
    def start_log_monitoring(self):
        """Start the log monitoring threads"""
        # Start background monitor thread
        monitor_thread = threading.Thread(target=self.monitor_logs, daemon=True)
        monitor_thread.start()
        
        # Start queue processor
        self.window.after(100, self.process_log_updates)
        
        # Initial log load
        self.window.after(500, self.update_log_displays)
        
    def clear_logs(self):
        """Clear both log files"""
        if messagebox.askyesno("Confirm", "Clear all logs? This action cannot be undone."):
            try:
                # Clear system logs
                with open(self.system_log_path, 'w') as f:
                    f.write(f"=== Logs cleared at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
                    
                # Clear alerts
                with open(self.alerts_log_path, 'w') as f:
                    f.write(f"=== Alerts cleared at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
                    
                self.update_log_displays()
                self.update_status("Logs cleared")
                messagebox.showinfo("Success", "Logs cleared successfully")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear logs: {e}")
                
    def export_logs(self):
        """Export logs to a file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"ids_logs_{timestamp}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as outfile:
                    outfile.write("="*60 + "\n")
                    outfile.write("SECURE INTRUSION DETECTION SYSTEM - LOG EXPORT\n")
                    outfile.write("="*60 + "\n")
                    outfile.write(f"Export Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    outfile.write(f"System: {platform.system()} {platform.release()}\n")
                    outfile.write("="*60 + "\n\n")
                    
                    outfile.write("="*60 + "\n")
                    outfile.write("SYSTEM LOGS\n")
                    outfile.write("="*60 + "\n")
                    if os.path.exists(self.system_log_path):
                        with open(self.system_log_path, 'r', encoding='utf-8') as infile:
                            outfile.write(infile.read())
                    else:
                        outfile.write("No system logs found.\n")
                    
                    outfile.write("\n\n" + "="*60 + "\n")
                    outfile.write("ALERTS\n")
                    outfile.write("="*60 + "\n")
                    if os.path.exists(self.alerts_log_path):
                        with open(self.alerts_log_path, 'r', encoding='utf-8') as infile:
                            outfile.write(infile.read())
                    else:
                        outfile.write("No alerts found.\n")
                            
                self.update_status(f"Logs exported to {os.path.basename(filename)}")
                messagebox.showinfo("Success", f"Logs exported successfully to:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export logs: {e}")
                
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?\nThis will stop all IDS processes."):
            self.running = False
            
            # Stop processes
            if self.server_process and self.server_process.poll() is None:
                self.stop_server()
            if self.agent_process and self.agent_process.poll() is None:
                self.stop_agent()
                
            self.window.destroy()
            
    def run(self):
        """Start the GUI application"""
        self.window.mainloop()

def main():
    """Main entry point"""
    try:
        # Create and run the application
        app = SecureIDSController()
        app.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        messagebox.showerror("Fatal Error", f"Application failed to start:\n{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()