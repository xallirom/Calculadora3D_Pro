import base64
from src.utils import resource_path

class PDFGenerator:
    @staticmethod
    def get_image_base64(path):
        try:
            with open(path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception:
            return ""

    @staticmethod
    def create_html(data, config):
        accent_color = config.get("pdf_accent_color", "#00796B")
        company_name = config.get("pdf_company_name", "Mi Empresa 3D")
        footer_text = config.get("pdf_footer_text", "Presupuesto válido por 15 días.")
        
        logo_path = config.get("pdf_logo_path", "")
        if not logo_path:
            logo_path = resource_path("resources/icons/logo_default.png")
            
        img_data = PDFGenerator.get_image_base64(logo_path)
        logo_html = f'<img src="data:image/png;base64,{img_data}" class="logo">' if img_data else f'<h1>{company_name}</h1>'

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; color: #333; margin: 40px; }}
                .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid {accent_color}; padding-bottom: 20px; }}
                .logo {{ max-height: 80px; }}
                .title {{ color: {accent_color}; font-size: 28px; font-weight: bold; text-align: right; }}
                .meta {{ text-align: right; color: #666; margin-top: 5px; }}
                
                h3 {{ color: {accent_color}; border-left: 5px solid {accent_color}; padding-left: 10px; margin-top: 30px; }}
                
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th {{ background-color: #f4f4f4; text-align: left; padding: 10px; color: #555; }}
                td {{ padding: 10px; border-bottom: 1px solid #eee; }}
                .num {{ text-align: right; font-weight: bold; }}
                
                .total-box {{ 
                    background-color: {accent_color}; 
                    color: white; 
                    padding: 15px; 
                    float: right; 
                    margin-top: 30px; 
                    font-size: 22px; 
                    border-radius: 8px; 
                    font-weight: bold;
                }}
                
                .footer {{ 
                    position: fixed; 
                    bottom: 0; 
                    width: 100%; 
                    text-align: center; 
                    color: #999; 
                    font-size: 12px; 
                    border-top: 1px solid #eee; 
                    padding-top: 10px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <div>{logo_html}</div>
                <div>
                    <div class="title">PRESUPUESTO</div>
                    <div class="meta">Fecha: {data['date']}</div>
                    <div class="meta">Modelo: {data['filename']}</div>
                </div>
            </div>

            <h3>Detalles Técnicos</h3>
            <table>
                <tr><th>Material</th><td>{data['material']}</td><th>Relleno</th><td>{data['infill']}%</td></tr>
                <tr><th>Volumen</th><td>{data['volume']} cm³</td><th>Tiempo Est.</th><td>{data['time']} h</td></tr>
                <tr><th>Peso</th><td>{data['weight']} g</td><th>Consumo</th><td>{data['watts']} W</td></tr>
            </table>

            <h3>Desglose Económico</h3>
            <table>
                <tr><td>Material</td><td class="num">€ {data['cost_mat']}</td></tr>
                <tr><td>Tiempo de Máquina & Amortización</td><td class="num">€ {data['cost_mach']}</td></tr>
                <tr><td>Consumo Eléctrico</td><td class="num">€ {data['cost_elec']}</td></tr>
                <tr><td>Post-Procesado / Pintura</td><td class="num">€ {data['cost_paint']}</td></tr>
                <tr><td>Tarifa Base + Extras</td><td class="num">€ {data['cost_base']}</td></tr>
                <tr><td><strong>Margen de Seguridad</strong></td><td class="num"><strong>€ {data['cost_safe']}</strong></td></tr>
            </table>

            <div class="total-box">
                TOTAL: € {data['total']}
            </div>

            <div class="footer">
                {footer_text}
            </div>
        </body>
        </html>
        """
        return html