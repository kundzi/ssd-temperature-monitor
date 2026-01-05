# SSD Temperature Monitor

Windows application to monitor SSD and CPU temperatures with always-on-top display.

## Requirements

- Windows 10/11
- Python 3.10+
- Administrator privileges (required for hardware sensor access)
- .NET Runtime (for LibreHardwareMonitor)

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Download LibreHardwareMonitor:
   - Download LibreHardwareMonitorLib.dll from https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases
   - Place the DLL in the `lib` folder

3. Run the application with administrator privileges:
```bash
python temp_monitor.py
```

## Configuration

Edit `settings.json` to customize:
- `update_interval`: Update frequency in seconds (default: 5)
- `window_position`: [x, y] coordinates (default: [10, 10])
- `font_size`: Display font size (default: 12)
- `window_opacity`: Transparency 0.0-1.0 (default: 0.9)
- `color_thresholds`: Temperature thresholds for color coding

## Color Coding

- **Green**: < 60°C (Safe)
- **Yellow**: 60-80°C (Warm)
- **Orange**: 80-90°C (Hot)
- **Red**: > 90°C (Critical)

## Building Executable

To create a standalone executable:

1. Install PyInstaller:
```powershell
pip install pyinstaller
```

2. Build the executable:
```powershell
python -m PyInstaller --onefile --windowed --noconsole --name "TempMonitor" --add-data "lib\LibreHardwareMonitorLib.dll;lib" --add-data "settings.json;." temp_monitor.py
```

3. The executable will be created in the `dist` folder:
```
dist\TempMonitor.exe
```

The executable is self-contained and can be run on any Windows machine without Python installed. It will automatically request administrator privileges when launched.

## Auto-Start on Windows Boot

To run the temperature monitor automatically at startup:

### Method 1: Startup Folder (Recommended)

1. Press `Win + R` to open Run dialog
2. Type `shell:startup` and press Enter
3. Create a shortcut to `TempMonitor.exe` in the opened folder
4. The application will start automatically on next login (UAC prompt will appear once)

### Method 2: Task Scheduler (No UAC Prompt)

For silent startup without UAC prompt:

1. Open Task Scheduler (`Win + R`, type `taskschd.msc`)
2. Click "Create Task" (not "Create Basic Task")
3. **General tab:**
   - Name: "Temperature Monitor"
   - Check "Run with highest privileges"
   - Configure for: Windows 10/11
4. **Triggers tab:**
   - New → Begin: "At log on"
   - Specific user: Your username
5. **Actions tab:**
   - New → Action: "Start a program"
   - Program: Browse to `TempMonitor.exe`
6. **Conditions tab:**
   - Uncheck "Start only if on AC power"
7. Click OK and enter your password if prompted

The application will now start automatically at login without showing a UAC prompt.
