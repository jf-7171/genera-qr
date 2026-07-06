"""
Generador de Códigos QR para Genera QR
Toma la Tabla de Símbolos y genera las imágenes PNG
"""
import os
import qrcode
try:
    from symbol_table import SymbolTable
except ImportError:
    from .symbol_table import SymbolTable

class QRGenerator:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        # Crear la carpeta de salida si no existe
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_all(self, symbol_table):
        """
        Genera todos los QRs registrados en la tabla de símbolos.
        :param symbol_table: Instancia de SymbolTable ya validada.
        :return: Lista de rutas de archivos generados.
        """
        generated_files = []
        
        for qr_info in symbol_table.get_all_qrs():
            qr_id = qr_info['id']
            qr_type = qr_info['type']
            params = qr_info['parameters']
            filename = qr_info['filename']
            
            # 1. Formatear los datos según el tipo de QR
            qr_data = self._format_data(qr_type, params)
            
            # 2. Generar la imagen
            filepath = os.path.join(self.output_dir, filename)
            self._create_qr_image(qr_data, filepath)
            
            generated_files.append(filepath)
            print(f"✅ QR generado: {filepath}")
            
        return generated_files

    def _format_data(self, qr_type, params):
        """Convierte los parámetros en el formato estándar de cada tipo de QR"""
        if qr_type == 'wifi':
            # Formato estándar WIFI:T:WPA;S:Nombre;P:Password;H:false;;
            seguridad = params.get('seguridad', 'WPA')
            oculto = 'true' if params.get('oculto') == 'si' else 'false'
            return f"WIFI:T:{seguridad};S:{params.get('nombre', '')};P:{params.get('password', '')};H:{oculto};;"
            
        elif qr_type == 'contacto':
            # Formato vCard estándar
            vcard = "BEGIN:VCARD\nVERSION:3.0\n"
            vcard += f"FN:{params.get('nombre', '')}\n"
            if 'telefono' in params: vcard += f"TEL:{params.get('telefono', '')}\n"
            if 'email' in params: vcard += f"EMAIL:{params.get('email', '')}\n"
            vcard += "END:VCARD"
            return vcard
            
        elif qr_type == 'url':
            return params.get('direccion', '')
            
        elif qr_type == 'email':
            # Formato mailto
            return f"mailto:{params.get('email', '')}"
            
        elif qr_type == 'sms':
            return f"SMSTO:{params.get('telefono', '')}:{params.get('mensaje', '')}"
            
        return ""

    def _create_qr_image(self, data, filepath):
        """Crea la imagen PNG del QR"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        # Crear imagen (fondo blanco, QR negro)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filepath)


# ===== PRUEBA RÁPIDA =====
if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    from semantic import SemanticAnalyzer
    
    codigo_prueba = """
    QR wifi
        nombre "Red_Vecinal"
        password "vecinos2026"
        seguridad "WPA"
        guardar "qr_wifi.png"
    FIN_QR
    
    QR url
        direccion "https://juntavecinal.org"
        guardar "qr_web.png"
    FIN_QR
    """
    
    # Pipeline completo
    lexer = Lexer(codigo_prueba)
    tokens, lex_errors = lexer.tokenize()
    
    parser = Parser(tokens)
    ast, parse_errors = parser.parse()
    
    analyzer = SemanticAnalyzer(ast)
    symbol_table, semantic_errors = analyzer.analyze()
    
    print("--- GENERACIÓN DE QRs ---")
    if not lex_errors and not parse_errors and not semantic_errors:
        generator = QRGenerator()
        generator.generate_all(symbol_table)
        print("\n ¡Todos los QRs se generaron correctamente!")
    else:
        print("❌ No se pueden generar los QRs debido a errores en fases anteriores.")
        if lex_errors: print(lex_errors)
        if parse_errors: print(parse_errors)
        if semantic_errors: print(semantic_errors)