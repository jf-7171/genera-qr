"""
Tabla de Símbolos para Genera QR
Almacena información de cada bloque QR definido en el código fuente
"""

class SymbolTable:
    def __init__(self):
        """Inicializa la tabla de símbolos vacía"""
        self.symbols = {}  # Diccionario: {id_qr: {info}}
        self.current_id = 0
        self.filenames = {}  # Para validar nombres de archivo únicos
    
    def generate_id(self):
        """Genera un ID único para cada QR"""
        self.current_id += 1
        return f"QR_{self.current_id}"
    
    def add_qr(self, qr_type):
        """
        Agrega un nuevo QR a la tabla
        :param qr_type: Tipo de QR (wifi, contacto, url, etc.)
        :return: ID del QR creado
        """
        qr_id = self.generate_id()
        self.symbols[qr_id] = {
            'id': qr_id,
            'type': qr_type,
            'parameters': {},
            'filename': None
        }
        return qr_id
    
    def add_parameter(self, qr_id, param_name, param_value):
        """
        Agrega un parámetro a un QR específico
        :param qr_id: ID del QR
        :param param_name: Nombre del parámetro (nombre, password, etc.)
        :param param_value: Valor del parámetro
        """
        if qr_id in self.symbols:
            self.symbols[qr_id]['parameters'][param_name] = param_value
    
    def set_filename(self, qr_id, filename):
        """
        Establece el nombre de archivo de salida para un QR
        :param qr_id: ID del QR
        :param filename: Nombre del archivo PNG
        :return: True si éxito, False si el nombre ya existe
        """
        if qr_id not in self.symbols:
            return False
        
        # Validar que el nombre de archivo no esté duplicado
        if filename in self.filenames and self.filenames[filename] != qr_id:
            return False
        
        self.symbols[qr_id]['filename'] = filename
        self.filenames[filename] = qr_id
        return True
    
    def get_qr(self, qr_id):
        """
        Obtiene la información de un QR
        :param qr_id: ID del QR
        :return: Diccionario con la información del QR o None
        """
        return self.symbols.get(qr_id)
    
    def get_all_qrs(self):
        """
        Obtiene todos los QRs registrados
        :return: Lista de todos los QRs
        """
        return list(self.symbols.values())
    
    def validate_required_params(self, qr_id):
        """
        Valida que un QR tenga los parámetros obligatorios según su tipo
        :param qr_id: ID del QR
        :return: (bool, str) - (Es válido, Mensaje de error si aplica)
        """
        qr = self.get_qr(qr_id)
        if not qr:
            return False, f"QR {qr_id} no existe"
        
        params = qr['parameters']
        qr_type = qr['type']
        
        # Validaciones según el tipo de QR
        if qr_type == 'wifi':
            if 'nombre' not in params:
                return False, f"QR wifi requiere parámetro 'nombre'"
            if 'password' not in params:
                return False, f"QR wifi requiere parámetro 'password'"
        
        elif qr_type == 'contacto':
            if 'nombre' not in params:
                return False, f"QR contacto requiere parámetro 'nombre'"
            if 'telefono' not in params:
                return False, f"QR contacto requiere parámetro 'telefono'"
        
        elif qr_type == 'url':
            if 'direccion' not in params:
                return False, f"QR url requiere parámetro 'direccion'"
        
        elif qr_type == 'email':
            if 'email' not in params:
                return False, f"QR email requiere parámetro 'email'"
        
        # Validar que tenga archivo de salida
        if not qr['filename']:
            return False, f"QR {qr_id} requiere parámetro 'guardar'"
        
        return True, "OK"
    
    def validate_filename_unique(self, filename):
        """
        Valida que un nombre de archivo no esté duplicado
        :param filename: Nombre del archivo
        :return: True si está disponible, False si ya existe
        """
        return filename not in self.filenames
    
    def clear(self):
        """Limpia toda la tabla de símbolos"""
        self.symbols.clear()
        self.filenames.clear()
        self.current_id = 0
    
    def __str__(self):
        """Representación en string de la tabla de símbolos"""
        result = "=== TABLA DE SÍMBOLOS ===\n"
        for qr_id, qr_info in self.symbols.items():
            result += f"\n{qr_id}:\n"
            result += f"  Tipo: {qr_info['type']}\n"
            result += f"  Parámetros: {qr_info['parameters']}\n"
            result += f"  Archivo: {qr_info['filename']}\n"
        return result




 