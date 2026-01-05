# Setup Instructions

## Step 1: Install Python Dependencies

```powershell
pip install -r requirements.txt
```

## Step 2: Download LibreHardwareMonitor

1. Go to https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases
2. Download the latest release ZIP file
3. Extract the ZIP file
4. Copy `LibreHardwareMonitorLib.dll` to the `lib` folder in this project

The file structure should look like:
```
d:\ssd-t-monitor\
├── lib\
│   └── LibreHardwareMonitorLib.dll  <-- Place DLL here
├── temp_monitor.py
├── hardware_monitor.py
├── settings.json
└── requirements.txt
```

## Step 3: Run the Application

**Recommended:** Double-click `run_monitor.bat` to run without console window.

**Or** run from command line without console:
```powershell
Start-Process -Verb RunAs -FilePath "C:\Program Files\Python312\pythonw.exe" -ArgumentList "d:\ssd-t-monitor\temp_monitor.py"
```

**Or** run with console (for debugging):
```powershell
Start-Process -Verb RunAs -FilePath "C:\Program Files\Python312\python.exe" -ArgumentList "d:\ssd-t-monitor\temp_monitor.py"
```

The application will automatically request administrator privileges (UAC prompt).

## Step 4: Configure Settings (Optional)

Edit `settings.json` to customize:

- **update_interval**: How often to refresh temperatures (seconds)
- **window_position**: [x, y] screen coordinates
- **font_size**: Display font size
- **font_family**: Font name (e.g., "Consolas", "Arial")
- **window_opacity**: Transparency (0.0 = fully transparent, 1.0 = opaque)
- **color_thresholds**: Temperature ranges for color coding
  - green: Safe temperature maximum
  - yellow: Warm temperature maximum
  - orange: Hot temperature maximum
  - (Above orange = Red/Critical)
- **background_color**: Background color in hex format
- **show_console**: Show Python console window for debugging (true/false)

## Usage

- **Left-click and drag**: Move the window
- **Right-click**: Open context menu
  - Reload Settings: Refresh configuration from settings.json
  - Refresh Now: Force immediate temperature update
  - Exit: Close the application

## Troubleshooting

### "LibreHardwareMonitorLib.dll not found"
Make sure you've downloaded the DLL and placed it in the `lib` folder.

### "Admin Required" error
The application needs administrator privileges to access hardware sensors. Right-click `temp_monitor.py` and select "Run as administrator", or the application will prompt for elevation automatically.

### Temperature shows "N/A"
- **SSD**: Some SSDs don't expose temperature sensors, especially older SATA drives. NVMe drives usually have temperature sensors.
- **CPU**: This should work on most systems. If it shows N/A, try running the test script:
  ```powershell
  python hardware_monitor.py
  ```

### Application won't start
1. Check that Python 3.10+ is installed: `python --version`
2. Verify all dependencies are installed: `pip list`
3. Check if .NET runtime is installed (required for LibreHardwareMonitor)

## Creating Startup Shortcut (Optional)

To run automatically at Windows startup:

1. Press `Win + R` and type `shell:startup`, press Enter
2. Create a shortcut to `temp_monitor.py` in the Startup folder
3. Right-click the shortcut → Properties
4. In the "Target" field, add the Python path:
   ```
   C:\Python310\python.exe "d:\ssd-t-monitor\temp_monitor.py"
   ```
5. Change "Run" to "Minimized"
6. Click "Advanced" and check "Run as administrator"

## Building Executable (Optional)

To create a standalone .exe file:

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --add-data "lib;lib" --add-data "settings.json;." temp_monitor.py
```

The executable will be in the `dist` folder.
