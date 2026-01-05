"""
SSD/CPU Temperature Monitor
Displays real-time temperature data in an always-on-top window
"""

import tkinter as tk
from tkinter import messagebox
import json
import os
import sys
import ctypes
import threading
import time


class TemperatureMonitor:
    def __init__(self):
        self.root = tk.Tk()
        self.settings = self.load_settings()
        self.hardware_monitor = None
        self.running = True
        
        # Initialize GUI
        self.setup_window()
        self.create_widgets()
        
        # Check admin privileges
        if not self.is_admin():
            messagebox.showerror("Admin Required", 
                               "This application requires administrator privileges to access hardware sensors.\n"
                               "Please run as administrator.")
            self.show_error_overlay("Run as Administrator Required")
        else:
            # Initialize hardware monitoring in separate thread
            threading.Thread(target=self.initialize_hardware, daemon=True).start()
    
    def load_settings(self):
        """Load settings from JSON file"""
        default_settings = {
            "update_interval": 5,
            "window_position": [10, 10],
            "font_size": 12,
            "font_family": "Consolas",
            "window_opacity": 0.9,
            "color_thresholds": {
                "green": 60,
                "yellow": 80,
                "orange": 90
            },
            "background_color": "#000000",
            "show_labels": True
        }
        
        try:
            if os.path.exists('settings.json'):
                with open('settings.json', 'r') as f:
                    loaded = json.load(f)
                    default_settings.update(loaded)
        except Exception as e:
            print(f"Error loading settings: {e}")
        
        return default_settings
    
    def is_admin(self):
        """Check if running with administrator privileges"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False
    
    def setup_window(self):
        """Configure the main window"""
        self.root.title("Temperature Monitor")
        
        # Remove window decorations
        self.root.overrideredirect(True)
        
        # Set window properties
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', self.settings['window_opacity'])
        
        # Set background color
        self.root.configure(bg=self.settings['background_color'])
        
        # Position window
        x, y = self.settings['window_position']
        self.root.geometry(f"+{x}+{y}")
        
        # Bind right-click for context menu
        self.root.bind('<Button-3>', self.show_context_menu)
        
        # Bind for window dragging
        self.root.bind('<Button-1>', self.start_move)
        self.root.bind('<B1-Motion>', self.on_move)
    
    def create_widgets(self):
        """Create display labels"""
        self.frame = tk.Frame(self.root, bg=self.settings['background_color'], padx=10, pady=5)
        self.frame.pack()
        
        font_config = (self.settings['font_family'], self.settings['font_size'])
        
        # SSD Temperature Label
        self.ssd_label = tk.Label(
            self.frame,
            text="SSD: --°C",
            font=font_config,
            fg="#00FF00",
            bg=self.settings['background_color']
        )
        self.ssd_label.pack(anchor='w')
        
        # CPU Temperature Label
        self.cpu_label = tk.Label(
            self.frame,
            text="CPU: --°C",
            font=font_config,
            fg="#00FF00",
            bg=self.settings['background_color']
        )
        self.cpu_label.pack(anchor='w')
        
        # Error/Status Label (hidden by default)
        self.status_label = tk.Label(
            self.frame,
            text="",
            font=(self.settings['font_family'], self.settings['font_size'] - 2),
            fg="#FF0000",
            bg=self.settings['background_color']
        )
    
    def show_error_overlay(self, message):
        """Show error message in the window"""
        self.status_label.config(text=message)
        self.status_label.pack(anchor='w')
    
    def start_move(self, event):
        """Start window drag"""
        self.x = event.x
        self.y = event.y
    
    def on_move(self, event):
        """Handle window drag"""
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")
    
    def show_context_menu(self, event):
        """Show right-click context menu"""
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Reload Settings", command=self.reload_settings)
        menu.add_command(label="Refresh Now", command=self.force_refresh)
        menu.add_separator()
        menu.add_command(label="Exit", command=self.quit_app)
        
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
    
    def reload_settings(self):
        """Reload settings from file"""
        self.settings = self.load_settings()
        self.root.attributes('-alpha', self.settings['window_opacity'])
        x, y = self.settings['window_position']
        self.root.geometry(f"+{x}+{y}")
        messagebox.showinfo("Settings", "Settings reloaded successfully")
    
    def force_refresh(self):
        """Force immediate temperature update"""
        if self.hardware_monitor:
            threading.Thread(target=self.update_temperatures, daemon=True).start()
    
    def quit_app(self):
        """Exit application"""
        self.running = False
        self.root.quit()
    
    def initialize_hardware(self):
        """Initialize hardware monitoring (runs in separate thread)"""
        try:
            from hardware_monitor import HardwareMonitor
            self.hardware_monitor = HardwareMonitor()
            
            if self.hardware_monitor.initialize():
                # Clear error message if any
                self.root.after(0, self.status_label.pack_forget)
                # Start temperature update loop
                self.temperature_update_loop()
            else:
                self.root.after(0, self.show_error_overlay, "Failed to initialize sensors")
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.root.after(0, self.show_error_overlay, error_msg)
    
    def temperature_update_loop(self):
        """Main loop for updating temperatures"""
        while self.running:
            try:
                self.update_temperatures()
                time.sleep(self.settings['update_interval'])
            except Exception as e:
                print(f"Update error: {e}")
                time.sleep(self.settings['update_interval'])
    
    def update_temperatures(self):
        """Update temperature displays"""
        if not self.hardware_monitor:
            return
        
        try:
            # Get temperatures
            ssd_temp = self.hardware_monitor.get_ssd_temperature()
            cpu_temp = self.hardware_monitor.get_cpu_temperature()
            
            # Update labels on main thread
            self.root.after(0, self._update_labels, ssd_temp, cpu_temp)
        except Exception as e:
            print(f"Temperature read error: {e}")
    
    def _update_labels(self, ssd_temp, cpu_temp):
        """Update label text and colors (must run on main thread)"""
        # Update SSD
        if ssd_temp is not None:
            self.ssd_label.config(
                text=f"SSD: {ssd_temp}°C",
                fg=self.get_color(ssd_temp)
            )
        else:
            self.ssd_label.config(text="SSD: N/A", fg="#808080")
        
        # Update CPU
        if cpu_temp is not None:
            self.cpu_label.config(
                text=f"CPU: {cpu_temp}°C",
                fg=self.get_color(cpu_temp)
            )
        else:
            self.cpu_label.config(text="CPU: N/A", fg="#808080")
    
    def get_color(self, temp):
        """Get color based on temperature thresholds"""
        thresholds = self.settings['color_thresholds']
        
        if temp < thresholds['green']:
            return "#00FF00"  # Green
        elif temp < thresholds['yellow']:
            return "#FFFF00"  # Yellow
        elif temp < thresholds['orange']:
            return "#FFA500"  # Orange
        else:
            return "#FF0000"  # Red
    
    def run(self):
        """Start the application"""
        self.root.mainloop()


def main():
    """Main entry point"""
    # Always check for admin privileges and elevate if needed
    if not ctypes.windll.shell32.IsUserAnAdmin():
        # Not running as admin - try to elevate
        try:
            if getattr(sys, 'frozen', False):
                # Running as compiled exe
                executable = sys.executable
            else:
                # Running as Python script
                executable = sys.executable
            
            # Launch elevated version
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", executable, " ".join(sys.argv), None, 1
            )
            sys.exit(0)
        except Exception as e:
            # Elevation failed - continue without admin but show error
            print(f"Elevation failed: {e}")
    
    app = TemperatureMonitor()
    app.run()


if __name__ == "__main__":
    main()
