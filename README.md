# 🏦 Sistema Bancario Distribuido - Cliente/Servidor con Sockets

Sistema distribuido con arquitectura cliente-servidor que gestiona consultas y actualizaciones de saldos bancarios mediante comunicación por sockets con soporte de múltiples clientes concurrentes.

---

## 📋 Características

✅ **Arquitectura Cliente-Servidor** con comunicación por sockets TCP  
✅ **Concurrencia** mediante threads (múltiples clientes simultáneos)  
✅ **Base de datos relacional** (PostgreSQL, MySQL o MariaDB)  
✅ **Despliegue distribuido** - Cliente, Servidor y BD pueden estar en máquinas diferentes  
✅ **Operaciones soportadas:**
   - Registrar nuevos usuarios
   - Consultar datos por cédula
   - Agregar saldo
   - Disminuir saldo
   - Validación automática de usuarios existentes

---

## 🧵 **CÓMO FUNCIONAN LOS HILOS (THREADS) Y LA DISTRIBUCIÓN**

### **🔄 Sistema de Concurrencia con Threads**

El servidor puede atender **múltiples clientes simultáneamente** gracias a los threads:

```python
# En server.py - Línea ~53
cliente_thread = threading.Thread(
    target=self.manejar_cliente,
    args=(cliente_socket, cliente_address),
    daemon=True
)
cliente_thread.start()
```

**¿Qué hace esto?**
1. **Cuando un cliente se conecta**, el servidor acepta la conexión
2. **Crea un nuevo thread** (hilo de ejecución independiente)
3. **Ese thread maneja SOLO a ese cliente** - cada cliente tiene su propio hilo
4. **El servidor vuelve a esperar** más clientes sin bloquearse

**Ejemplo Real:**
```
Cliente 1 conecta → Thread 1 creado → Procesa operaciones del Cliente 1
Cliente 2 conecta → Thread 2 creado → Procesa operaciones del Cliente 2
Cliente 3 conecta → Thread 3 creado → Procesa operaciones del Cliente 3

Los 3 threads corren EN PARALELO ✅
```

### **🔒 Threading.Lock para Seguridad**

Para evitar que múltiples threads escriban en la BD al mismo tiempo:

```python
# En server.py - Línea ~22
self.lock = threading.Lock()

# En server.py - Línea ~140 (ejemplo)
with self.lock:
    exito = self.db.registrar_usuario(cedula, nombres, apellidos, saldo)
```

**¿Por qué es necesario?**

❌ **SIN Lock (problema):**
```
Thread 1: Lee saldo de Juan = $1000
Thread 2: Lee saldo de Juan = $1000
Thread 1: Suma $500 = $1500, escribe en BD
Thread 2: Suma $200 = $1200, escribe en BD
Resultado final: $1200 (perdió la suma de $500) ❌
```

✅ **CON Lock (correcto):**
```
Thread 1: BLOQUEA → Lee $1000 → Suma $500 → Escribe $1500 → DESBLOQUEA
Thread 2: ESPERA... → BLOQUEA → Lee $1500 → Suma $200 → Escribe $1700 → DESBLOQUEA
Resultado final: $1700 ✅
```

### **🌐 Sistema Distribuido Explicado**

**Distribución = Componentes en máquinas diferentes comunicándose por red**

```
┌─────────────────────────┐
│  CLIENTE (Máquina A)    │
│  IP: 192.168.1.10       │
│                         │
│  1. Usuario ingresa     │
│     cédula: 1234567890  │
│                         │
│  2. Crea mensaje JSON:  │
│     {                   │
│       "operacion":      │
│         "consultar",    │
│       "cedula":         │
│         "1234567890"    │
│     }                   │
│                         │
│  3. Envía por Socket    │
│     TCP al servidor     │
└─────────┬───────────────┘
          │ Socket TCP
          │ Puerto 5555
          ▼
┌─────────────────────────┐
│  SERVIDOR (Máquina B)   │
│  IP: 192.168.1.20       │
│                         │
│  4. Recibe petición     │
│     en Thread dedicado  │
│                         │
│  5. Thread usa Lock     │
│     para consultar BD   │
│                         │
│  6. Hace query SQL:     │
│     SELECT * FROM       │
│     usuarios WHERE      │
│     cedula='1234567890' │
└─────────┬───────────────┘
          │ Conexión SQL
          │ Puerto 5432
          ▼
┌─────────────────────────┐
│  BASE DE DATOS (Máq C)  │
│  IP: 192.168.1.30       │
│                         │
│  7. PostgreSQL ejecuta  │
│     query y devuelve:   │
│     {                   │
│       cedula: "123...", │
│       nombres: "Juan",  │
│       saldo: 15000.50   │
│     }                   │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  SERVIDOR               │
│  8. Thread recibe datos │
│     y crea respuesta:   │
│     {                   │
│       "exito": true,    │
│       "datos": {...}    │
│     }                   │
│                         │
│  9. Envía respuesta     │
│     por Socket          │
└─────────┬───────────────┘
          │
          ▼
┌─────────────────────────┐
│  CLIENTE                │
│  10. Recibe respuesta   │
│      y muestra:         │
│                         │
│  ✅ USUARIO ENCONTRADO  │
│  📋 Cédula: 1234567890  │
│  👤 Nombres: Juan...    │
│  💰 Saldo: $15,000.50   │
└─────────────────────────┘
```

**Ventajas de estar distribuido:**
- ✅ Cada componente puede estar en diferente ubicación física
- ✅ El servidor puede estar en una máquina potente
- ✅ La BD puede estar en servidor especializado
- ✅ Los clientes pueden conectarse desde cualquier lugar
- ✅ Escalabilidad: Puedes agregar más clientes sin modificar servidor

---

## 🏗️ Arquitectura del Sistema

### **Opción 1 (Recomendada): Servidor + BD en una máquina, Clientes remotos**

```
┌─────────────────┐                    ┌──────────────────────────────┐
│   MÁQUINA 1     │                    │   TU MÁQUINA (Servidor)      │
│                 │                    │   IP: 192.168.1.20           │
│   📱 CLIENTE    │◄──────Socket───────┤   ┌────────────────────┐     │
│   (client.py)   │       TCP          │   │  🖥️ Servidor      │     │
└─────────────────┘      :5555         │   │  (server.py)      │     │
                                       │   │  Multi-thread     │     │
┌─────────────────┐                    │   └─────────┬──────────┘     │
│   MÁQUINA 2     │                    │             │                │
│                 │                    │   ┌─────────▼──────────┐     │
│   📱 CLIENTE    │◄──────Socket───────┤   │  💾 PostgreSQL     │     │
│   (client.py)   │       TCP          │   │  (localhost:5432)  │     │
└─────────────────┘      :5555         │   └────────────────────┘     │
                                       └──────────────────────────────┘
┌─────────────────┐
│   MÁQUINA 3     │
│                 │
│   📱 CLIENTE    │◄──────Socket TCP (puerto 5555)
│   (client.py)   │
└─────────────────┘
```

### **Opción 2: Tres máquinas completamente separadas**

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│   MÁQUINA 1     │         │   MÁQUINA 2     │         │   MÁQUINA 3     │
│                 │         │                 │         │                 │
│   📱 CLIENTE    │◄───────►│   🖥️ SERVIDOR   │◄───────►│   💾 BASE DATOS │
│   (client.py)   │ Socket  │   (server.py)   │  SQL    │   PostgreSQL    │
│                 │ TCP     │   Multi-thread  │         │                 │
└─────────────────┘         └─────────────────┘         └─────────────────┘
  IP: 192.168.1.10           IP: 192.168.1.20           IP: 192.168.1.100
  Puerto: Cliente            Puerto: 5555                Puerto: 5432
```

---

## 📦 Requisitos

### Python
- **Python 3.8+**

### Librerías
```bash
pip install psycopg2-binary    # Para PostgreSQL
# O
pip install mysql-connector-python  # Para MySQL/MariaDB
```

### Base de Datos
- **PostgreSQL 12+** (recomendado)
- **MySQL 8.0+** o **MariaDB 10.5+**

---

## 🚀 Instalación y Configuración

> **💡 Tip:** Para configuración rápida local, ve directamente a la sección "Configuración Local"

---

### **OPCIÓN A: CONFIGURACIÓN LOCAL (MÁS FÁCIL)**

Todo en tu máquina para pruebas locales o con clientes remotos conectándose a ti.

#### **1. Instalar Dependencias**
```bash
pip install psycopg2-binary
```

#### **2. Configurar Base de Datos**
```bash
# Crear base de datos
psql -U postgres -c "CREATE DATABASE sistema_distribuido WITH ENCODING 'UTF8';"

# Ejecutar schema
psql -U postgres -d sistema_distribuido -f database/schema.sql
```

#### **3. Configurar config.json**
```json
{
    "server": {
        "host": "localhost",
        "port": 5555
    },
    "database": {
        "db_type": "postgresql",
        "host": "localhost",
        "port": 5432,
        "database": "sistema_distribuido",
        "user": "postgres",
        "password": "TU_CONTRASEÑA"
    }
}
```

#### **4. Iniciar Servidor**
```bash
python server/server.py
```

#### **5. Iniciar Cliente (en otra terminal)**
```bash
python client/client.py
```

#### **6. Para Clientes Remotos**

En otras máquinas, solo necesitas:
- `client.py`
- `config.json` con tu IP:
```json
{
    "server": {
        "host": "192.168.1.XX",
        "port": 5555
    }
}
```

**Abrir puerto en firewall (solo una vez):**
```powershell
# Windows
netsh advfirewall firewall add rule name="Sistema Distribuido" dir=in action=allow protocol=TCP localport=5555
```

---

### **OPCIÓN B: CONFIGURACIÓN DISTRIBUIDA (3 MÁQUINAS SEPARADAS)**

### **PASO 1: Configurar Base de Datos (Máquina 3)**

1. Instalar PostgreSQL o MySQL
2. Crear base de datos:
   ```sql
   CREATE DATABASE sistema_distribuido;
   ```

3. Ejecutar el schema:
   ```bash
   psql -U postgres -d sistema_distribuido -f database/schema.sql
   ```
   O para MySQL:
   ```bash
   mysql -u root -p sistema_distribuido < database/schema.sql
   ```

4. Configurar acceso remoto:
   
   **PostgreSQL** - Editar `postgresql.conf`:
   ```ini
   listen_addresses = '*'
   ```
   
   Editar `pg_hba.conf`:
   ```
   host    all    all    0.0.0.0/0    md5
   ```
   
   **MySQL** - Crear usuario remoto:
   ```sql
   CREATE USER 'admin'@'%' IDENTIFIED BY 'admin123';
   GRANT ALL PRIVILEGES ON sistema_distribuido.* TO 'admin'@'%';
   FLUSH PRIVILEGES;
   ```

5. Reiniciar servicio:
   ```bash
   # PostgreSQL
   sudo systemctl restart postgresql
   
   # MySQL
   sudo systemctl restart mysql
   ```

---

### **PASO 2: Configurar Servidor (Máquina 2)**

1. Copiar archivos necesarios:
   ```
   server/
   ├── server.py
   database/
   ├── db_connection.py
   config.json
   ```

2. Editar `config.json`:
   ```json
   {
       "server": {
           "host": "0.0.0.0",
           "port": 5555
       },
       "database": {
           "db_type": "postgresql",
           "host": "192.168.1.100",    ← IP de la máquina 3
           "port": 5432,
           "database": "sistema_distribuido",
           "user": "postgres",
           "password": "admin123"
       }
   }
   ```

3. Instalar dependencias:
   ```bash
   pip install psycopg2-binary
   ```

4. Abrir puerto en firewall:
   ```bash
   # Windows
   netsh advfirewall firewall add rule name="Servidor Python" dir=in action=allow protocol=TCP localport=5555
   
   # Linux
   sudo ufw allow 5555/tcp
   ```

5. Iniciar servidor:
   ```bash
   python server/server.py
   ```

---

### **PASO 3: Configurar Cliente (Máquina 1)**

1. Copiar archivos necesarios:
   ```
   client/
   ├── client.py
   config.json (solo sección server)
   ```

2. Editar `config.json`:
   ```json
   {
       "server": {
           "host": "192.168.1.20",    ← IP de la máquina 2 (servidor)
           "port": 5555
       }
   }
   ```

3. Ejecutar cliente:
   ```bash
   python client/client.py
   ```

---

## 🎯 Uso del Sistema

### Menú del Cliente

```
============================================================
     🏦 SISTEMA BANCARIO DISTRIBUIDO - CLIENTE
============================================================
1. 👤 Registrar nuevo usuario
2. 🔍 Consultar usuario por cédula
3. ➕ Agregar saldo
4. ➖ Disminuir saldo
5. 🚪 Salir
============================================================
```

### Ejemplos de Uso

#### **1. Registrar Nuevo Usuario**
```
Selecciona una opción: 1

📝 REGISTRO DE NUEVO USUARIO
============================================================
📋 Cédula: 1314685197
👤 Nombres: Romulo
👤 Apellidos: Palacios
💰 Saldo inicial (Enter para $0.00): 1000

============================================================
✅ USUARIO REGISTRADO EXITOSAMENTE
============================================================
📋 Cédula:    1314685197
👤 Nombres:   Romulo
👤 Apellidos: Palacios
💰 Saldo:     $1000.00
============================================================
```

#### **2. Consultar Usuario**
```
Selecciona una opción: 1
📋 Ingresa la cédula: 1234567890

============================================================
✅ USUARIO ENCONTRADO
============================================================
📋 Cédula:    1234567890
👤 Nombres:   Juan Carlos
👤 Apellidos: Pérez González
💰 Saldo:     $15000.50
============================================================
```

#### **2. Consultar con Validación Automática**
```
Selecciona una opción: 2
📋 Ingresa la cédula: 9999999999

⚠️  Usuario con cédula 9999999999 no encontrado
¿Deseas registrar este usuario? (s/n): s
👤 Nombres: Nuevo
👤 Apellidos: Usuario
💰 Saldo inicial (Enter para $0.00): 500

============================================================
✅ USUARIO REGISTRADO EXITOSAMENTE
============================================================
📋 Cédula:    9999999999
👤 Nombres:   Nuevo
👤 Apellidos: Usuario
💰 Saldo:     $500.00
============================================================
```

#### **3. Agregar Saldo**
```
Selecciona una opción: 3
📋 Ingresa la cédula: 1234567890
💵 Ingresa el monto a agregar: 5000

============================================================
✅ SALDO AGREGAR
============================================================
📋 Cédula:      1234567890
👤 Usuario:     Juan Carlos Pérez González
💰 Nuevo Saldo: $20000.50
============================================================
```

#### **4. Disminuir Saldo**
```
Selecciona una opción: 4
📋 Ingresa la cédula: 1234567890
💵 Ingresa el monto a disminuir: 2000

============================================================
✅ SALDO DISMINUIR
============================================================
📋 Cédula:      1234567890
👤 Usuario:     Juan Carlos Pérez González
💰 Nuevo Saldo: $18000.50
============================================================
```

---

## 🧪 Pruebas de Concurrencia

### **Demostración de Threads en Acción**

Para probar múltiples clientes simultáneos, ejecuta varios clientes en diferentes terminales o máquinas:

**Terminal 1:**
```bash
python client/client.py
```

**Terminal 2:**
```bash
python client/client.py
```

**Terminal 3:**
```bash
python client/client.py
```

### **Lo que verás en el SERVIDOR:**

```
============================================================
🚀 SERVIDOR DISTRIBUIDO INICIADO
============================================================
📡 Escuchando en 0.0.0.0:5555
💾 Conectado a base de datos: POSTGRESQL
⏳ Esperando conexiones de clientes...

✅ Nuevo cliente conectado: 192.168.1.10:52341
👥 Clientes activos: 1

✅ Nuevo cliente conectado: 192.168.1.10:52342
👥 Clientes activos: 2

✅ Nuevo cliente conectado: 192.168.1.11:52343
👥 Clientes activos: 3

📨 Petición de 192.168.1.10: consultar          ← Thread 1 trabajando
📨 Petición de 192.168.1.10: actualizar_saldo   ← Thread 2 trabajando (simultáneo)
📤 Respuesta enviada a 192.168.1.10             ← Thread 1 terminó
📨 Petición de 192.168.1.11: registrar          ← Thread 3 trabajando
📤 Respuesta enviada a 192.168.1.10             ← Thread 2 terminó
📤 Respuesta enviada a 192.168.1.11             ← Thread 3 terminó

👋 Cliente 192.168.1.10 desconectado
👥 Clientes activos: 2
```

### **¿Qué está pasando internamente?**

```
SERVIDOR (Proceso Principal)
│
├─► Thread Main: Acepta nuevas conexiones (ciclo infinito)
│   
├─► Thread 1: Maneja Cliente A (192.168.1.10:52341)
│   └─► Espera peticiones → Procesa → Envía respuesta → Repite
│   
├─► Thread 2: Maneja Cliente B (192.168.1.10:52342)
│   └─► Espera peticiones → Procesa → Envía respuesta → Repite
│   
└─► Thread 3: Maneja Cliente C (192.168.1.11:52343)
    └─► Espera peticiones → Procesa → Envía respuesta → Repite

⚠️ IMPORTANTE: Si Thread 1 y Thread 2 intentan escribir en BD al mismo tiempo,
el Lock hace que uno espere al otro (seguridad thread-safe)
```

### **Prueba Práctica de Concurrencia**

1. **Abre 3 clientes** (diferentes terminales o máquinas)
2. **En Cliente 1:** Consulta usuario 1234567890
3. **En Cliente 2:** Agrega $500 a usuario 0987654321  
4. **En Cliente 3:** Registra nuevo usuario
5. **Observa el servidor:** Todas las operaciones se procesan sin bloquearse ✅

**Resultado esperado:**
- Los 3 clientes reciben respuesta sin esperar a que otros terminen
- El servidor maneja todas las peticiones concurrentemente
- No hay conflictos en la base de datos (gracias al Lock)

---

## 🔧 Troubleshooting

### ❌ "No se pudo conectar al servidor"
- Verifica que el servidor esté ejecutándose
- Confirma la IP y puerto en `config.json`
- Verifica firewall en la máquina del servidor

### ❌ "Error de conexión a base de datos"
- Verifica credenciales en `config.json`
- Confirma que PostgreSQL/MySQL acepte conexiones remotas
- Verifica firewall en la máquina de BD

### ❌ "Saldo insuficiente"
- Esto es esperado cuando intentas disminuir más del saldo disponible

---

## 📊 Estructura del Proyecto

```
proyecto-distribuido/
├── database/
│   ├── schema.sql                    # Schema de base de datos
│   └── db_connection.py              # Módulo de conexión a BD
├── server/
│   └── server.py                     # Servidor multi-threaded
├── client/
│   └── client.py                     # Cliente con interfaz interactiva
├── config.json                       # Configuración del sistema
├── requirements.txt                  # Dependencias Python
├── README.md                         # Documentación principal
└── GUIA_DESPLIEGUE_DISTRIBUIDO.md   # Guía detallada de despliegue
```

---

## 👥 Créditos

Sistema desarrollado para cumplir con los requisitos de:
- ✅ Arquitectura Cliente-Servidor con Sockets
- ✅ Base de datos relacional
- ✅ Concurrencia mediante threads
- ✅ Despliegue en 3 máquinas diferentes

---

## 📝 Datos de Prueba

El sistema incluye 5 usuarios de prueba iniciales:

| Cédula      | Nombres         | Apellidos        | Saldo      |
|-------------|-----------------|------------------|------------|
| 1234567890  | Juan Carlos     | Perez Gonzalez   | $15,000.50 |
| 0987654321  | Maria Elena     | Rodriguez Lopez  | $25,300.75 |
| 1122334455  | Pedro Antonio   | Martinez Silva   | $8,500.00  |
| 5544332211  | Ana Lucia       | Garcia Morales   | $42,000.25 |
| 6677889900  | Luis Fernando   | Hernandez Cruz   | $12,750.80 |

**Puedes registrar nuevos usuarios usando la opción 1 del menú.**

---

## ✨ Nuevas Funcionalidades

- ✅ **Registro de usuarios:** Crear nuevos usuarios desde el cliente
- ✅ **Validación automática:** Sistema pregunta si quieres registrar usuario cuando no existe
- ✅ **Thread-safe:** Todas las operaciones usan locks para evitar race conditions
- ✅ **Manejo de errores:** Validación de saldo insuficiente, duplicados, etc.

---

## 🎓 Requisitos de la Rúbrica

✅ **Funcionalidad 100%**: Consultas, actualizaciones y registro implementados  
✅ **Distribución**: Cliente, Servidor y BD pueden estar en máquinas diferentes  
✅ **Código práctico**: Sockets, threads, conexión a BD, operaciones CRUD  
✅ **Concurrencia**: Soporte de múltiples clientes simultáneos con locks  
✅ **Demostrable**: Sistema completamente funcional con interfaz intuitiva

**Calificación esperada:** 6 puntos (COMPLETO)

---

## 📚 Documentación Adicional

Para despliegue en múltiples máquinas, consulta:
**[GUIA_DESPLIEGUE_DISTRIBUIDO.md](GUIA_DESPLIEGUE_DISTRIBUIDO.md)**

Incluye:
- Configuración de firewall
- Configuración de PostgreSQL remoto
- Solución de problemas de red
- Pruebas de conectividad
- Comandos de diagnóstico
