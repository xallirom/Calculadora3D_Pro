class CostCalculator:
    @staticmethod
    def calculate_budget(volume_cm3, area_cm2, material_data, 
                         infill_percentage, print_time_hours, 
                         machine_hourly_rate, 
                         watts, electricity_cost,
                         paint_rate, base_fee, extras,
                         safety_margin):
        
        effective_volume = volume_cm3 * infill_percentage
        density = material_data.get('density', 1.0)
        weight_grams = effective_volume * density
        cost_per_kg = material_data.get('cost', 20.0)
        material_cost = (weight_grams / 1000.0) * cost_per_kg
        
        machine_maintenance_cost = print_time_hours * machine_hourly_rate
        
        energy_kwh = (watts / 1000.0) * print_time_hours
        energy_cost = energy_kwh * electricity_cost
        
        paint_cost = area_cm2 * paint_rate
        
        subtotal = material_cost + machine_maintenance_cost + energy_cost + paint_cost + base_fee + extras
        
        safety_cost = subtotal * (safety_margin / 100.0)
        
        total = subtotal + safety_cost
        
        return {
            "weight_g": weight_grams,
            "material_cost": material_cost,
            "machine_cost": machine_maintenance_cost,
            "energy_cost": energy_cost,
            "paint_cost": paint_cost,
            "safety_cost": safety_cost,
            "subtotal": subtotal,
            "total_cost": total
        }