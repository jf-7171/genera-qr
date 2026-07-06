"""
Analizador Semántico para Genera QR
Valida el significado de las instrucciones y pobla la Tabla de Símbolos
"""
import re
try:
    from symbol_table import SymbolTable
except ImportError:
    from .symbol_table import SymbolTable

class SemanticAnalyzer:
    def __init__(self, ast):
        self.ast = ast
        self.symbol_table = SymbolTable()
        self.errors = []

    def analyze(self):
        """
        Punto de entrada del análisis semántico.
        :return: (Tabla de Símbolos poblada, lista_de_errores)
        """
        if 'blocks' not in self.ast:
            self.errors.append("Error semántico: El AST no contiene bloques QR.")
            return self.symbol_table, self.errors

        for block in self.ast['blocks']:
            self.process_block(block)

        return self.symbol_table, self.errors

    def process_block(self, block):
        """Procesa un bloque QR individual"""
        qr_type = block.get('qr_type')
        params = block.get('parameters', {})
        
        # 1. Crear el QR en la tabla de símbolos
        qr_id = self.symbol_table.add_qr(qr_type)
        
        # 2. Validar y agregar parámetros
        for param_name, param_value in params.items():
            # Validar formato de parámetros específicos
            error = self.validate_param_format(param_name, param_value, qr_type)
            if error:
                self.errors.append(f"Error en QR {qr_id}: {error}")
                continue # No agregar parámetros inválidos a la tabla
            
            # Agregar a la tabla de símbolos
            self.symbol_table.add_parameter(qr_id, param_name, param_value)
            
            # Si es el parámetro 'guardar', registrar el archivo
            if param_name == 'guardar':
                success = self.symbol_table.set_filename(qr_id, param_value)
                if not success:
                    self.errors.append(f"Error en QR {qr_id}: El nombre de archivo '{param_value}' ya está en uso o es inválido.")

        # 3. Validar parámetros obligatorios al final del bloque
        is_valid, msg = self.symbol_table.validate_required_params(qr_id)
        if not is_valid:
            self.errors.append(f"Error en QR {qr_id} ({qr_type}): {msg}")

    def validate_param_format(self, name, value, qr_type):
        """Valida el formato de valores específicos"""
        if name == 'email' and '@' not in value:
            return f"El email '{value}' no contiene el símbolo '@'."
        
        if name == 'telefono' and not value.startswith('+'):
            return f"El teléfono '{value}' debe comenzar con '+' (ej. +591...)."
            
        if name == 'seguridad' and value not in ['WPA', 'WPA2', 'WEP', 'nopass']:
            return f"Seguridad '{value}' no válida. Debe ser WPA, WPA2, WEP o nopass."
            
        if name == 'oculto' and value not in ['si', 'no']:
            return f"Oculto '{value}' no válido. Debe ser 'si' o 'no'."
            
        if name == 'direccion' and not (value.startswith('http://') or value.startswith('https://')):
            return f"La dirección URL '{value}' debe empezar con http:// o https://."

        return None # Sin errores

# ===== PRUEBA RÁPIDA =====
if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    
    # Nota: El teléfono de abajo tiene un error intencional (falta el +)
    codigo_prueba = """
    QR wifi
        nombre "Red_Vecinal"
        password "vecinos2026"
        seguridad "WPA2"
        guardar "qr_wifi.png"
    FIN_QR
    
    QR contacto
        nombre "Juan"
        telefono "12345" 
        guardar "qr_juan.png"
    FIN_QR
    """
    
    # Fases previas
    lexer = Lexer(codigo_prueba)
    tokens, lex_errors = lexer.tokenize()
    
    parser = Parser(tokens)
    ast, parse_errors = parser.parse()
    
    print("--- ANÁLISIS SEMÁNTICO ---")
    if not lex_errors and not parse_errors:
        analyzer = SemanticAnalyzer(ast)
        symbol_table, semantic_errors = analyzer.analyze()
        
        if semantic_errors:
            print("❌ Errores semánticos encontrados:")
            for err in semantic_errors:
                print(f"  - {err}")
        else:
            print("✅ Análisis semántico exitoso.\n")
            print(symbol_table)
    else:
        print("️ Hay errores en fases anteriores, no se puede realizar el análisis semántico.")