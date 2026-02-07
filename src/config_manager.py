import json
import os
import sys

class ConfigManager:
    def __init__(self):
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        self.config_file = os.path.join(base_path, "config.json")
        
        self.default_config = {
            "materials": {
                "PLA": {'density': 1.24, 'cost': 20.00},
                "PETG": {'density': 1.27, 'cost': 23.00},
                "ABS": {'density': 1.04, 'cost': 22.00},
                "Resina Estándar": {'density': 1.20, 'cost': 40.00}
            },
            "paint_cost_per_cm2": 0.02,
            "machine_hourly_cost": 0.20,
            "printer_power_watts": 300,
            "electricity_cost_kwh": 0.15,
            "safety_margin_percent": 10,
            "base_fee": 5.00,
            "additional_costs": 0.00,
            "last_selected_material": "PLA"
        }
        self.data = self.default_config.copy()
        self.load()

    def load(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.data.update(loaded)
            except Exception as e:
                print(f"Error cargando config: {e}")

    def save(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando config: {e}")
            return False

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value