"""
Hardware Monitor Module
Interfaces with LibreHardwareMonitor to read SSD and CPU temperatures
"""

import clr
import os
import sys
from pathlib import Path


class HardwareMonitor:
    def __init__(self):
        self.computer = None
        self.ssd_sensor = None
        self.cpu_sensors = []
        self.initialized = False
    
    def initialize(self):
        """Initialize LibreHardwareMonitor"""
        try:
            # Find LibreHardwareMonitorLib.dll
            dll_paths = [
                os.path.join(os.path.dirname(__file__), 'lib', 'LibreHardwareMonitorLib.dll'),
                os.path.join(os.path.dirname(__file__), 'LibreHardwareMonitorLib.dll'),
                'LibreHardwareMonitorLib.dll'
            ]
            
            dll_path = None
            for path in dll_paths:
                if os.path.exists(path):
                    dll_path = os.path.abspath(path)
                    break
            
            if not dll_path:
                print("Error: LibreHardwareMonitorLib.dll not found")
                print("Please download it from https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases")
                print(f"and place it in: {dll_paths[0]}")
                return False
            
            # Add reference to the DLL
            clr.AddReference(dll_path)
            
            # Import LibreHardwareMonitor types
            from LibreHardwareMonitor import Hardware
            
            # Create computer instance
            self.computer = Hardware.Computer()
            self.computer.IsCpuEnabled = True
            self.computer.IsGpuEnabled = False
            self.computer.IsMemoryEnabled = False
            self.computer.IsMotherboardEnabled = False
            self.computer.IsControllerEnabled = False
            self.computer.IsNetworkEnabled = False
            self.computer.IsStorageEnabled = True
            
            # Open hardware monitoring
            self.computer.Open()
            
            # Find sensors
            self._find_sensors()
            
            self.initialized = True
            return True
            
        except Exception as e:
            print(f"Initialization error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _find_sensors(self):
        """Locate SSD and CPU temperature sensors"""
        if not self.computer:
            return
        
        try:
            from LibreHardwareMonitor.Hardware import SensorType, HardwareType
            
            # Get system drive letter
            system_drive = os.getenv('SystemDrive', 'C:')
            
            for hardware in self.computer.Hardware:
                hardware.Update()
                
                # Find CPU sensors
                if hardware.HardwareType == HardwareType.Cpu:
                    for sensor in hardware.Sensors:
                        if sensor.SensorType == SensorType.Temperature:
                            # Store all CPU core temperature sensors
                            self.cpu_sensors.append(sensor)
                
                # Find SSD sensors (Storage devices)
                elif hardware.HardwareType in [HardwareType.Storage]:
                    # Try to identify system drive
                    is_system_drive = False
                    hardware_name = str(hardware.Name).upper()
                    
                    # Check if this is likely the system drive
                    # LibreHardwareMonitor doesn't directly expose drive letters,
                    # so we'll monitor the first SSD we find with temperature sensor
                    for sensor in hardware.Sensors:
                        if sensor.SensorType == SensorType.Temperature:
                            if not self.ssd_sensor:  # Use first SSD with temp sensor
                                self.ssd_sensor = sensor
                                print(f"Monitoring SSD: {hardware.Name}")
                            break
                
                # Check sub-hardware (some sensors are nested)
                for subhardware in hardware.SubHardware:
                    subhardware.Update()
                    for sensor in subhardware.Sensors:
                        if sensor.SensorType == SensorType.Temperature:
                            if subhardware.HardwareType == HardwareType.Cpu:
                                self.cpu_sensors.append(sensor)
            
            print(f"Found {len(self.cpu_sensors)} CPU temperature sensors")
            print(f"Found SSD sensor: {self.ssd_sensor is not None}")
            
        except Exception as e:
            print(f"Error finding sensors: {e}")
            import traceback
            traceback.print_exc()
    
    def get_ssd_temperature(self):
        """Get primary SSD temperature"""
        if not self.initialized or not self.ssd_sensor:
            return None
        
        try:
            # Update hardware to get fresh readings
            if self.ssd_sensor.Hardware:
                self.ssd_sensor.Hardware.Update()
            
            value = self.ssd_sensor.Value
            if value is not None:
                return int(value)
            return None
        except Exception as e:
            print(f"Error reading SSD temperature: {e}")
            return None
    
    def get_cpu_temperature(self):
        """Get hottest CPU core temperature"""
        if not self.initialized or not self.cpu_sensors:
            return None
        
        try:
            max_temp = None
            
            for sensor in self.cpu_sensors:
                # Update hardware to get fresh readings
                if sensor.Hardware:
                    sensor.Hardware.Update()
                
                value = sensor.Value
                if value is not None:
                    temp = int(value)
                    if max_temp is None or temp > max_temp:
                        max_temp = temp
            
            return max_temp
        except Exception as e:
            print(f"Error reading CPU temperature: {e}")
            return None
    
    def close(self):
        """Clean up hardware monitoring"""
        try:
            if self.computer:
                self.computer.Close()
        except:
            pass


# Test function
if __name__ == "__main__":
    print("Testing Hardware Monitor...")
    monitor = HardwareMonitor()
    
    if monitor.initialize():
        print("\nInitialization successful!")
        print(f"SSD Temperature: {monitor.get_ssd_temperature()}°C")
        print(f"CPU Temperature: {monitor.get_cpu_temperature()}°C")
    else:
        print("\nInitialization failed!")
    
    monitor.close()
