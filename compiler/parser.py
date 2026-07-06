"""
Analizador Sintáctico (Parser) para Genera QR
Construye el Árbol de Sintaxis Abstracta (AST) a partir de los Tokens
"""
try:
    from lexer import TokenType
except ImportError:
    from .lexer import TokenType

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current_token(self):
        """Obtiene el token actual sin avanzar"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, token_type):
        """
        Consume el token actual si coincide con el tipo esperado.
        Si no coincide, registra un error sintáctico y avanza para evitar bucles infinitos.
        """
        token = self.current_token()
        if token and token.type == token_type:
            self.pos += 1
            return token
        else:
            expected = token_type.name
            actual = token.type.name if token else "EOF"
            line = token.line if token else "?"
            self.errors.append(f"Error sintáctico en línea {line}: Se esperaba {expected}, pero se encontró {actual}")
            # Recuperación de errores básica: avanzar un token
            self.pos += 1
            return None

    def parse(self):
        """
        Punto de entrada del parser.
        :return: (AST, lista_de_errores)
        """
        ast = {'type': 'Program', 'blocks': []}
        
        # Mientras haya tokens, intentar parsear bloques QR
        while self.current_token() is not None:
            block = self.parse_qr_block()
            if block:
                ast['blocks'].append(block)
                
        return ast, self.errors

    def parse_qr_block(self):
        """
        Regla: <qr_bloque> ::= "QR" <tipo_qr> <parametros>+ "FIN_QR"
        """
        # 1. Consumir "QR"
        self.eat(TokenType.TOK_QR)
        
        # 2. Consumir el tipo (wifi, contacto, etc.)
        type_token = self.eat(TokenType.TOK_TIPO)
        qr_type = type_token.value if type_token else 'unknown'
        
        # 3. Consumir parámetros hasta encontrar "FIN_QR"
        params = {}
        while self.current_token() and self.current_token().type != TokenType.TOK_FIN_QR:
            param = self.parse_parameter()
            if param:
                params[param['name']] = param['value']
                
        # 4. Consumir "FIN_QR"
        self.eat(TokenType.TOK_FIN_QR)
        
        # Retornar el nodo del AST para este bloque
        return {
            'type': 'QRBlock',
            'qr_type': qr_type,
            'parameters': params
        }

    def parse_parameter(self):
        """
        Regla: <parametro> ::= <TOK_PARAM> <TOK_CADENA>
        """
        # 1. Consumir el nombre del parámetro (nombre, password, etc.)
        param_token = self.eat(TokenType.TOK_PARAM)
        param_name = param_token.value if param_token else 'unknown'
        
        # 2. Consumir el valor (la cadena entre comillas)
        value_token = self.eat(TokenType.TOK_CADENA)
        param_value = value_token.value if value_token else ''
        
        return {'name': param_name, 'value': param_value}


# ===== PRUEBA RÁPIDA =====
if __name__ == "__main__":
    # Simulamos la salida del Lexer
    from lexer import Lexer
    
    codigo_prueba = """
    QR wifi
        nombre "Red_Vecinal"
        password "vecinos2026"
        guardar "qr_wifi.png"
    FIN_QR
    
    QR contacto
        nombre "Juan"
        telefono "+59171234567"
        guardar "qr_juan.png"
    FIN_QR
    """
    
    # Fase 1: Lexer
    lexer = Lexer(codigo_prueba)
    tokens, lex_errors = lexer.tokenize()
    
    print("--- FASE LÉXICA ---")
    if lex_errors:
        for e in lex_errors: print(e)
    else:
        print(f"✅ {len(tokens)} tokens generados.\n")
        
    # Fase 2: Parser
    parser = Parser(tokens)
    ast, parse_errors = parser.parse()
    
    print("--- FASE SINTÁCTICA (AST) ---")
    if parse_errors:
        for e in parse_errors: print(e)
    else:
        print("✅ Análisis sintáctico exitoso.\n")
        
    # Imprimir el AST formateado
    import json
    print(json.dumps(ast, indent=4, ensure_ascii=False))