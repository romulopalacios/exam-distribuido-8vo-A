"""
CLIENTE PARA SISTEMA DISTRIBUIDO
Se conecta al servidor para realizar consultas y actualizaciones
"""

import socket
import json
import os
from typing import Optional, Dict


class ClienteDistribuido:
    """Cliente para conectarse al servidor distribuido"""
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        self.host = host
        self.port = port
        self.socket = None
        self.conectado = False
    
    def conectar(self) -> bool:
        """Establece conexión con el servidor"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.conectado = True
            print(f"✅ Conectado al servidor {self.host}:{self.port}\n")
            return True
        except ConnectionRefusedError:
            print(f"❌ No se pudo conectar al servidor {self.host}:{self.port}")
            print("   Verifica que el servidor esté en ejecución\n")
            return False
        except Exception as e:
            print(f"❌ Error de conexión: {e}\n")
            return False
    
    def desconectar(self):
        """Cierra la conexión con el servidor"""
        if self.socket:
            self.socket.close()
            self.conectado = False
            print("\n🔌 Desconectado del servidor")
    
    def enviar_peticion(self, peticion: dict) -> Optional[Dict]:
        """Envía una petición al servidor y retorna la respuesta"""
        if not self.conectado:
            print("❌ No hay conexión con el servidor")
            return None
        
        try:
            # Enviar petición
            mensaje = json.dumps(peticion).encode('utf-8')
            self.socket.send(mensaje)
            
            # Recibir respuesta
            respuesta = self.socket.recv(4096).decode('utf-8')
            return json.loads(respuesta)
        
        except Exception as e:
            print(f"❌ Error en la comunicación: {e}")
            return None
    
    def consultar_usuario(self, cedula: str):
        """Consulta los datos de un usuario por cédula"""
        peticion = {
            'operacion': 'consultar',
            'cedula': cedula
        }
        
        respuesta = self.enviar_peticion(peticion)
        
        if respuesta:
            if respuesta['exito']:
                datos = respuesta['datos']
                print("\n" + "="*60)
                print("✅ USUARIO ENCONTRADO")
                print("="*60)
                print(f"📋 Cédula:    {datos['cedula']}")
                print(f"👤 Nombres:   {datos['nombres']}")
                print(f"👤 Apellidos: {datos['apellidos']}")
                print(f"💰 Saldo:     ${datos['saldo']:.2f}")
                print("="*60 + "\n")
            else:
                print(f"\n⚠️  {respuesta['mensaje']}\n")
    
    def registrar_usuario(self, cedula: str, nombres: str, apellidos: str, saldo: float = 0.00):
        """Registra un nuevo usuario en el sistema"""
        peticion = {
            'operacion': 'registrar',
            'cedula': cedula,
            'nombres': nombres,
            'apellidos': apellidos,
            'saldo': saldo
        }
        
        respuesta = self.enviar_peticion(peticion)
        
        if respuesta:
            if respuesta['exito']:
                datos = respuesta['datos']
                print("\n" + "="*60)
                print("✅ USUARIO REGISTRADO EXITOSAMENTE")
                print("="*60)
                print(f"📋 Cédula:    {datos['cedula']}")
                print(f"👤 Nombres:   {datos['nombres']}")
                print(f"👤 Apellidos: {datos['apellidos']}")
                print(f"💰 Saldo:     ${datos['saldo']:.2f}")
                print("="*60 + "\n")
            else:
                print(f"\n⚠️  {respuesta['mensaje']}\n")
    
    def actualizar_saldo(self, cedula: str, monto: float, tipo: str):
        """
        Actualiza el saldo de un usuario
        tipo: 'agregar' o 'disminuir'
        """
        peticion = {
            'operacion': 'actualizar_saldo',
            'cedula': cedula,
            'monto': monto,
            'tipo': tipo
        }
        
        respuesta = self.enviar_peticion(peticion)
        
        if respuesta:
            if respuesta['exito']:
                datos = respuesta['datos']
                print("\n" + "="*60)
                print(f"✅ SALDO {tipo.upper()}")
                print("="*60)
                print(f"📋 Cédula:      {datos['cedula']}")
                print(f"👤 Usuario:     {datos['nombres']} {datos['apellidos']}")
                print(f"💰 Nuevo Saldo: ${datos['saldo']:.2f}")
                print("="*60 + "\n")
            else:
                print(f"\n⚠️  {respuesta['mensaje']}\n")


def mostrar_menu():
    """Muestra el menú principal"""
    print("\n" + "="*60)
    print("     🏦 SISTEMA BANCARIO DISTRIBUIDO - CLIENTE")
    print("="*60)
    print("1. 👤 Registrar nuevo usuario")
    print("2. 🔍 Consultar usuario por cédula")
    print("3. ➕ Agregar saldo")
    print("4. ➖ Disminuir saldo")
    print("5. 🚪 Salir")
    print("="*60)


def main():
    """Función principal del cliente"""
    # Cargar configuración
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            host = config['server']['host']
            port = config['server']['port']
    except FileNotFoundError:
        print("⚠️  Archivo config.json no encontrado")
        host = input("Ingresa la IP del servidor: ").strip() or 'localhost'
        port = int(input("Ingresa el puerto del servidor (5555): ").strip() or '5555')
    
    # Crear cliente y conectar
    cliente = ClienteDistribuido(host, port)
    
    if not cliente.conectar():
        return
    
    try:
        while True:
            mostrar_menu()
            opcion = input("Selecciona una opción: ").strip()
            
            if opcion == '1':
                # Registrar nuevo usuario
                print("\n📝 REGISTRO DE NUEVO USUARIO")
                print("="*60)
                cedula = input("📋 Cédula: ").strip()
                nombres = input("👤 Nombres: ").strip()
                apellidos = input("👤 Apellidos: ").strip()
                saldo_input = input("💰 Saldo inicial (Enter para $0.00): ").strip()
                
                if cedula and nombres and apellidos:
                    try:
                        saldo = float(saldo_input) if saldo_input else 0.00
                        if saldo >= 0:
                            cliente.registrar_usuario(cedula, nombres, apellidos, saldo)
                        else:
                            print("⚠️  El saldo inicial no puede ser negativo\n")
                    except ValueError:
                        print("⚠️  Saldo inválido\n")
                else:
                    print("⚠️  Datos incompletos\n")
            
            elif opcion == '2':
                # Consultar usuario
                cedula = input("\n📋 Ingresa la cédula: ").strip()
                if cedula:
                    respuesta = cliente.enviar_peticion({'operacion': 'consultar', 'cedula': cedula})
                    if respuesta and not respuesta['exito']:
                        print(f"\n⚠️  Usuario con cédula {cedula} no encontrado")
                        registrar = input("¿Deseas registrar este usuario? (s/n): ").strip().lower()
                        if registrar == 's':
                            nombres = input("👤 Nombres: ").strip()
                            apellidos = input("👤 Apellidos: ").strip()
                            saldo_input = input("💰 Saldo inicial (Enter para $0.00): ").strip()
                            if nombres and apellidos:
                                try:
                                    saldo = float(saldo_input) if saldo_input else 0.00
                                    if saldo >= 0:
                                        cliente.registrar_usuario(cedula, nombres, apellidos, saldo)
                                    else:
                                        print("⚠️  El saldo inicial no puede ser negativo\n")
                                except ValueError:
                                    print("⚠️  Saldo inválido\n")
                    else:
                        cliente.consultar_usuario(cedula)
                else:
                    print("⚠️  Cédula no válida\n")
            
            elif opcion == '3':
                # Agregar saldo
                cedula = input("\n📋 Ingresa la cédula: ").strip()
                
                # Verificar si existe el usuario primero
                respuesta_consulta = cliente.enviar_peticion({'operacion': 'consultar', 'cedula': cedula})
                if respuesta_consulta and not respuesta_consulta['exito']:
                    print(f"\n⚠️  Usuario con cédula {cedula} no encontrado")
                    registrar = input("¿Deseas registrar este usuario primero? (s/n): ").strip().lower()
                    if registrar == 's':
                        nombres = input("👤 Nombres: ").strip()
                        apellidos = input("👤 Apellidos: ").strip()
                        saldo_input = input("💰 Saldo inicial (Enter para $0.00): ").strip()
                        if nombres and apellidos:
                            try:
                                saldo = float(saldo_input) if saldo_input else 0.00
                                if saldo >= 0:
                                    cliente.registrar_usuario(cedula, nombres, apellidos, saldo)
                                else:
                                    print("⚠️  El saldo inicial no puede ser negativo\n")
                            except ValueError:
                                print("⚠️  Saldo inválido\n")
                    continue
                
                try:
                    monto = float(input("💵 Ingresa el monto a agregar: ").strip())
                    if monto > 0:
                        cliente.actualizar_saldo(cedula, monto, 'agregar')
                    else:
                        print("⚠️  El monto debe ser mayor a 0\n")
                except ValueError:
                    print("⚠️  Monto inválido\n")
            
            elif opcion == '4':
                # Disminuir saldo
                cedula = input("\n📋 Ingresa la cédula: ").strip()
                
                # Verificar si existe el usuario primero
                respuesta_consulta = cliente.enviar_peticion({'operacion': 'consultar', 'cedula': cedula})
                if respuesta_consulta and not respuesta_consulta['exito']:
                    print(f"\n⚠️  Usuario con cédula {cedula} no encontrado")
                    registrar = input("¿Deseas registrar este usuario primero? (s/n): ").strip().lower()
                    if registrar == 's':
                        nombres = input("👤 Nombres: ").strip()
                        apellidos = input("👤 Apellidos: ").strip()
                        saldo_input = input("💰 Saldo inicial (Enter para $0.00): ").strip()
                        if nombres and apellidos:
                            try:
                                saldo = float(saldo_input) if saldo_input else 0.00
                                if saldo >= 0:
                                    cliente.registrar_usuario(cedula, nombres, apellidos, saldo)
                                else:
                                    print("⚠️  El saldo inicial no puede ser negativo\n")
                            except ValueError:
                                print("⚠️  Saldo inválido\n")
                    continue
                
                try:
                    monto = float(input("💵 Ingresa el monto a disminuir: ").strip())
                    if monto > 0:
                        cliente.actualizar_saldo(cedula, monto, 'disminuir')
                    else:
                        print("⚠️  El monto debe ser mayor a 0\n")
                except ValueError:
                    print("⚠️  Monto inválido\n")
            
            elif opcion == '5':
                print("\n👋 ¡Hasta luego!")
                break
            
            else:
                print("\n⚠️  Opción no válida\n")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Cliente interrumpido por el usuario")
    finally:
        cliente.desconectar()


if __name__ == "__main__":
    main()
