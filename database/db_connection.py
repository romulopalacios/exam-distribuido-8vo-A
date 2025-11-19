"""
Módulo de Conexión a Base de Datos
Soporta: PostgreSQL, MySQL, MariaDB
"""

import psycopg2
try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

from typing import Optional, Dict, Any
import json
import os


class DatabaseConnection:
    """Gestor de conexión a base de datos con soporte multi-motor"""
    
    def __init__(self, config_path: str = "../config.json"):
        """Inicializa la conexión con archivo de configuración"""
        self.config = self._load_config(config_path)
        self.connection = None
        self.db_type = self.config.get('db_type', 'postgresql')
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Carga configuración desde archivo JSON"""
        config_file = os.path.join(os.path.dirname(__file__), config_path)
        try:
            with open(config_file, 'r', encoding='utf-8-sig') as f:
                return json.load(f)['database']
        except FileNotFoundError:
            print(f"⚠️  Archivo de configuración no encontrado: {config_file}")
            return self._get_default_config()
        except Exception as e:
            print(f"⚠️  Error al cargar configuración: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Configuración por defecto"""
        return {
            'host': 'localhost',
            'port': 5432,
            'database': 'sistema_distribuido',
            'user': 'postgres',
            'password': 'admin'
        }
    
    def connect(self) -> bool:
        """Establece conexión con la base de datos"""
        try:
            if self.db_type == 'postgresql':
                self.connection = psycopg2.connect(
                    host=self.config['host'],
                    port=self.config['port'],
                    database=self.config['database'],
                    user=self.config['user'],
                    password=self.config['password'],
                    client_encoding='utf8'
                )
            elif self.db_type in ['mysql', 'mariadb']:
                if not MYSQL_AVAILABLE:
                    print("❌ MySQL connector no instalado. Ejecuta: pip install mysql-connector-python")
                    return False
                self.connection = mysql.connector.connect(
                    host=self.config['host'],
                    port=self.config['port'],
                    database=self.config['database'],
                    user=self.config['user'],
                    password=self.config['password']
                )
            
            print(f"✅ Conexión exitosa a {self.db_type.upper()}")
            return True
        
        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    def disconnect(self):
        """Cierra la conexión a la base de datos"""
        if self.connection:
            self.connection.close()
            print("🔌 Desconectado de la base de datos")
    
    def consultar_usuario(self, cedula: str) -> Optional[Dict[str, Any]]:
        """Consulta datos de un usuario por cédula"""
        try:
            cursor = self.connection.cursor()
            query = "SELECT cedula, nombres, apellidos, saldo FROM usuarios WHERE cedula = %s"
            cursor.execute(query, (cedula,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return {
                    'cedula': result[0],
                    'nombres': result[1],
                    'apellidos': result[2],
                    'saldo': float(result[3])
                }
            return None
        
        except Exception as e:
            print(f"❌ Error en consulta: {e}")
            return None
    
    def registrar_usuario(self, cedula: str, nombres: str, apellidos: str, saldo: float = 0.00) -> bool:
        """
        Registra un nuevo usuario en el sistema
        """
        try:
            cursor = self.connection.cursor()
            
            # Verificar si el usuario ya existe
            cursor.execute("SELECT cedula FROM usuarios WHERE cedula = %s", (cedula,))
            if cursor.fetchone():
                print(f"⚠️  Usuario con cédula {cedula} ya existe")
                cursor.close()
                return False
            
            # Insertar nuevo usuario
            insert_query = """
                INSERT INTO usuarios (cedula, nombres, apellidos, saldo) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(insert_query, (cedula, nombres, apellidos, saldo))
            self.connection.commit()
            cursor.close()
            
            print(f"✅ Usuario registrado: {nombres} {apellidos} (Cédula: {cedula})")
            return True
        
        except Exception as e:
            self.connection.rollback()
            print(f"❌ Error al registrar usuario: {e}")
            return False
    
    def actualizar_saldo(self, cedula: str, monto: float, operacion: str) -> bool:
        """
        Actualiza el saldo de un usuario
        operacion: 'agregar' o 'disminuir'
        """
        try:
            cursor = self.connection.cursor()
            
            # Verificar si el usuario existe
            cursor.execute("SELECT saldo FROM usuarios WHERE cedula = %s", (cedula,))
            result = cursor.fetchone()
            
            if not result:
                print(f"⚠️  Usuario con cédula {cedula} no encontrado")
                cursor.close()
                return False
            
            saldo_actual = float(result[0])
            
            # Calcular nuevo saldo
            if operacion == 'agregar':
                nuevo_saldo = saldo_actual + monto
            elif operacion == 'disminuir':
                if saldo_actual < monto:
                    print(f"⚠️  Saldo insuficiente. Actual: ${saldo_actual:.2f}, Requerido: ${monto:.2f}")
                    cursor.close()
                    return False
                nuevo_saldo = saldo_actual - monto
            else:
                print(f"❌ Operación inválida: {operacion}")
                cursor.close()
                return False
            
            # Actualizar saldo
            update_query = """
                UPDATE usuarios 
                SET saldo = %s, fecha_actualizacion = CURRENT_TIMESTAMP 
                WHERE cedula = %s
            """
            cursor.execute(update_query, (nuevo_saldo, cedula))
            self.connection.commit()
            cursor.close()
            
            print(f"✅ Saldo actualizado: ${saldo_actual:.2f} → ${nuevo_saldo:.2f}")
            return True
        
        except Exception as e:
            self.connection.rollback()
            print(f"❌ Error al actualizar saldo: {e}")
            return False


# Función de prueba
if __name__ == "__main__":
    print("🧪 Probando conexión a base de datos...\n")
    
    db = DatabaseConnection()
    
    if db.connect():
        # Prueba de consulta
        print("\n--- PRUEBA DE CONSULTA ---")
        usuario = db.consultar_usuario('1234567890')
        if usuario:
            print(f"Usuario encontrado: {usuario['nombres']} {usuario['apellidos']}")
            print(f"Saldo actual: ${usuario['saldo']:.2f}")
        
        # Prueba de actualización
        print("\n--- PRUEBA DE ACTUALIZACIÓN ---")
        db.actualizar_saldo('1234567890', 500.00, 'agregar')
        
        # Verificar actualización
        usuario_actualizado = db.consultar_usuario('1234567890')
        if usuario_actualizado:
            print(f"Nuevo saldo: ${usuario_actualizado['saldo']:.2f}")
        
        db.disconnect()
