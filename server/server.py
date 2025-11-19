"""
SERVIDOR DISTRIBUIDO CON SOPORTE DE MÚLTIPLES CLIENTES
Maneja conexiones concurrentes mediante threads
"""

import socket
import threading
import json
import sys
import os

# Agregar path para importar db_connection
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'database'))
from db_connection import DatabaseConnection


class ServidorDistribuido:
    """Servidor multi-threaded para sistema de consultas y transacciones"""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clientes_activos = 0
        self.lock = threading.Lock()
        
        # Conexión a base de datos (compartida con lock)
        self.db = DatabaseConnection()
        
    def iniciar(self):
        """Inicia el servidor y escucha conexiones entrantes"""
        try:
            # Conectar a la base de datos
            if not self.db.connect():
                print("❌ No se pudo conectar a la base de datos")
                return
            
            # Crear socket del servidor
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            print("="*60)
            print("🚀 SERVIDOR DISTRIBUIDO INICIADO")
            print("="*60)
            print(f"📡 Escuchando en {self.host}:{self.port}")
            print(f"💾 Conectado a base de datos: {self.db.db_type.upper()}")
            print("⏳ Esperando conexiones de clientes...\n")
            
            # Aceptar conexiones
            while True:
                try:
                    cliente_socket, cliente_address = self.server_socket.accept()
                    
                    with self.lock:
                        self.clientes_activos += 1
                    
                    print(f"✅ Nuevo cliente conectado: {cliente_address[0]}:{cliente_address[1]}")
                    print(f"👥 Clientes activos: {self.clientes_activos}\n")
                    
                    # Crear thread para manejar el cliente
                    cliente_thread = threading.Thread(
                        target=self.manejar_cliente,
                        args=(cliente_socket, cliente_address),
                        daemon=True
                    )
                    cliente_thread.start()
                
                except KeyboardInterrupt:
                    print("\n⚠️  Servidor interrumpido por el usuario")
                    break
                except Exception as e:
                    print(f"❌ Error al aceptar conexión: {e}")
        
        finally:
            self.detener()
    
    def manejar_cliente(self, cliente_socket: socket.socket, cliente_address: tuple):
        """Maneja las peticiones de un cliente específico"""
        try:
            while True:
                # Recibir datos del cliente
                data = cliente_socket.recv(4096).decode('utf-8')
                
                if not data:
                    break
                
                # Procesar petición
                try:
                    peticion = json.loads(data)
                    print(f"📨 Petición de {cliente_address[0]}: {peticion.get('operacion', 'DESCONOCIDA')}")
                    
                    respuesta = self.procesar_peticion(peticion)
                    
                    # Enviar respuesta
                    cliente_socket.send(json.dumps(respuesta).encode('utf-8'))
                    print(f"📤 Respuesta enviada a {cliente_address[0]}\n")
                
                except json.JSONDecodeError:
                    error_response = {
                        'exito': False,
                        'mensaje': 'Formato JSON inválido'
                    }
                    cliente_socket.send(json.dumps(error_response).encode('utf-8'))
        
        except ConnectionResetError:
            print(f"🔌 Cliente {cliente_address[0]} desconectado abruptamente")
        except Exception as e:
            print(f"❌ Error manejando cliente {cliente_address[0]}: {e}")
        finally:
            cliente_socket.close()
            with self.lock:
                self.clientes_activos -= 1
            print(f"👋 Cliente {cliente_address[0]} desconectado")
            print(f"👥 Clientes activos: {self.clientes_activos}\n")
    
    def procesar_peticion(self, peticion: dict) -> dict:
        """Procesa una petición del cliente y retorna respuesta"""
        operacion = peticion.get('operacion')
        
        # OPERACIÓN: REGISTRAR USUARIO
        if operacion == 'registrar':
            cedula = peticion.get('cedula')
            nombres = peticion.get('nombres')
            apellidos = peticion.get('apellidos')
            saldo = peticion.get('saldo', 0.00)
            
            if not all([cedula, nombres, apellidos]):
                return {
                    'exito': False,
                    'mensaje': 'Datos incompletos (cedula, nombres, apellidos requeridos)'
                }
            
            try:
                saldo = float(saldo)
                if saldo < 0:
                    return {
                        'exito': False,
                        'mensaje': 'El saldo inicial no puede ser negativo'
                    }
            except ValueError:
                return {
                    'exito': False,
                    'mensaje': 'Saldo inválido'
                }
            
            # Usar lock para acceso thread-safe a la BD
            with self.lock:
                exito = self.db.registrar_usuario(cedula, nombres, apellidos, saldo)
            
            if exito:
                # Obtener datos del usuario registrado
                with self.lock:
                    usuario = self.db.consultar_usuario(cedula)
                
                return {
                    'exito': True,
                    'mensaje': 'Usuario registrado exitosamente',
                    'datos': usuario
                }
            else:
                return {
                    'exito': False,
                    'mensaje': 'No se pudo registrar el usuario (puede que ya exista)'
                }
        
        # OPERACIÓN: CONSULTAR
        elif operacion == 'consultar':
            cedula = peticion.get('cedula')
            
            if not cedula:
                return {
                    'exito': False,
                    'mensaje': 'Cédula no proporcionada'
                }
            
            # Usar lock para acceso thread-safe a la BD
            with self.lock:
                usuario = self.db.consultar_usuario(cedula)
            
            if usuario:
                return {
                    'exito': True,
                    'mensaje': 'Usuario encontrado',
                    'datos': usuario
                }
            else:
                return {
                    'exito': False,
                    'mensaje': f'Usuario con cédula {cedula} no encontrado'
                }
        
        # OPERACIÓN: ACTUALIZAR SALDO
        elif operacion == 'actualizar_saldo':
            cedula = peticion.get('cedula')
            monto = peticion.get('monto')
            tipo = peticion.get('tipo')  # 'agregar' o 'disminuir'
            
            if not all([cedula, monto, tipo]):
                return {
                    'exito': False,
                    'mensaje': 'Parámetros incompletos (cedula, monto, tipo)'
                }
            
            try:
                monto = float(monto)
                if monto <= 0:
                    return {
                        'exito': False,
                        'mensaje': 'El monto debe ser mayor a 0'
                    }
            except ValueError:
                return {
                    'exito': False,
                    'mensaje': 'Monto inválido'
                }
            
            # Usar lock para acceso thread-safe a la BD
            with self.lock:
                exito = self.db.actualizar_saldo(cedula, monto, tipo)
            
            if exito:
                # Obtener datos actualizados
                with self.lock:
                    usuario = self.db.consultar_usuario(cedula)
                
                return {
                    'exito': True,
                    'mensaje': f'Saldo {"incrementado" if tipo == "agregar" else "decrementado"} correctamente',
                    'datos': usuario
                }
            else:
                return {
                    'exito': False,
                    'mensaje': 'No se pudo actualizar el saldo'
                }
        
        # OPERACIÓN DESCONOCIDA
        else:
            return {
                'exito': False,
                'mensaje': f'Operación desconocida: {operacion}'
            }
    
    def detener(self):
        """Detiene el servidor y cierra conexiones"""
        print("\n🛑 Deteniendo servidor...")
        
        if self.server_socket:
            self.server_socket.close()
        
        if self.db:
            self.db.disconnect()
        
        print("✅ Servidor detenido correctamente")


def main():
    """Función principal para iniciar el servidor"""
    # Cargar configuración
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            host = config['server']['host']
            port = config['server']['port']
    except FileNotFoundError:
        print("⚠️  Archivo config.json no encontrado, usando valores por defecto")
        host = '0.0.0.0'
        port = 5555
    
    # Iniciar servidor
    servidor = ServidorDistribuido(host, port)
    servidor.iniciar()


if __name__ == "__main__":
    main()
