"""
Analizador Léxico para Genera QR
Convierte el código fuente en una lista de Tokens
"""
import re
from enum import Enum, auto

# 1. Definición de los tipos de Tokens
class TokenType(Enum):
    TOK_QR = auto()
    TOK_FIN_QR = auto()
    TOK_TIPO = auto()
    TOK_PARAM = auto()
    TOK_SEG = auto()
    TOK_CADENA = auto()
    TOK_ESPACIO = auto()
    TOK_ERROR = auto()

# 2. Patrones de Expresiones Regulares (en orden de prioridad)
TOKEN_PATTERNS = [
    (TokenType.TOK_QR, r'\bQR\b'),
    (TokenType.TOK_FIN_QR, r'\bFIN_QR\b'),
    (TokenType.TOK_TIPO, r'\b(wifi|contacto|url|sms|email)\b'),
    (TokenType.TOK_PARAM, r'\b(nombre|password|telefono|email|direccion|seguridad|oculto|guardar)\b'),
    (TokenType.TOK_SEG, r'\b(WPA|WEP|nopass|si|no)\b'),
    (TokenType.TOK_CADENA, r'"(?:[^"\\]|\\.)*"'),
    (TokenType.TOK_ESPACIO, r'\s+'),
]

# 3. Clase Token
class Token:
    def __init__(self, type, value, line):
        self.type = type
        self.value = value
        self.line = line

    def __repr__(self):
        return f'Token({self.type.name}, {repr(self.value)}, Línea {self.line})'

# 4. Clase Lexer (Analizador Léxico)
class Lexer:
    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []
        self.errors = []

    def tokenize(self):
        """
        Recorre el código fuente y genera la lista de tokens.
        :return: (lista_de_tokens, lista_de_errores)
        """
        pos = 0
        line = 1
        
        while pos < len(self.source_code):
            match = None
            
            # Intentar hacer match con cada patrón en el orden definido
            for token_type, pattern in TOKEN_PATTERNS:
                regex = re.compile(pattern)
                match = regex.match(self.source_code, pos)
                
                if match:
                    value = match.group(0)
                    
                    # Manejo especial para espacios (contar saltos de línea)
                    if token_type == TokenType.TOK_ESPACIO:
                        line += value.count('\n')
                        pos = match.end()
                        break # No guardamos el token de espacio, solo avanzamos
                    
                    # Manejo especial para cadenas (quitar las comillas)
                    if token_type == TokenType.TOK_CADENA:
                        value = value[1:-1] # Quita las comillas dobles
                        
                    self.tokens.append(Token(token_type, value, line))
                    pos = match.end()
                    break
            
            # Si ningún patrón hizo match, es un error léxico
            if not match:
                char = self.source_code[pos]
                self.errors.append(f"Error léxico en línea {line}: carácter no reconocido '{char}'")
                pos += 1
                
        return self.tokens, self.errors

# ===== PRUEBA RÁPIDA =====
if __name__ == "__main__":
    codigo_prueba = """
    QR wifi
        nombre "Red_Vecinal"
        password "vecinos2026"
        guardar "qr_wifi.png"
    FIN_QR
    """
    
    lexer = Lexer(codigo_prueba)
    tokens, errores = lexer.tokenize()
    
    print("--- TOKENS GENERADOS ---")
    for token in tokens:
        print(token)
        
    if errores:
        print("\n--- ERRORES ---")
        for error in errores:
            print(error)
    else:
        print("\n✅ Análisis léxico exitoso, sin errores.")