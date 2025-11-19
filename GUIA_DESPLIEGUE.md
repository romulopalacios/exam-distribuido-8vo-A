# 📘 Guía de Despliegue en 3 Máquinas

Esta guía te ayudará a desplegar el sistema en 3 computadores diferentes para cumplir con el requisito de **distribución** de la rúbrica.

---

## 🖥️ Asignación de Máquinas

| Máquina | Rol | IP Ejemplo | Componente | Puerto |
|---------|-----|------------|------------|--------|
| **PC-1** | Cliente | 192.168.1.10 | `client.py` | - |
| **PC-2** | Servidor | 192.168.1.20 | `server.py` + `db_connection.py` | 5555 |
| **PC-3** | Base Datos | 192.168.1.100 | PostgreSQL/MySQL | 5432/3306 |

---

## 🔧 MÁQUINA 3: Base de Datos

### Instalación PostgreSQL (Recomendado)

#### Windows
1. Descargar: https://www.postgresql.org/download/windows/
2. Instalar con estas opciones:
   - Usuario: `postgres`
   - Contraseña: `admin123`
   - Puerto: `5432`

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Configuración para Acceso Remoto

#### PostgreSQL

1. Editar `postgresql.conf`:
   ```bash
   # Windows: C:\Program Files\PostgreSQL\15\data\postgresql.conf
   # Linux: /etc/postgresql/15/main/postgresql.conf
   
   listen_addresses = '*'
   ```

2. Editar `pg_hba.conf`:
   ```bash
   # Agregar al final:
   host    all    all    0.0.0.0/0    md5
   ```

3. Reiniciar servicio:
   ```bash
   # Windows (PowerShell como Admin)
   Restart-Service postgresql-x64-15
   
   # Linux
   sudo systemctl restart postgresql
   ```

4. Crear base de datos y cargar schema:
   ```bash
   # Conectar como postgres
   psql -U postgres
   
   # Crear BD
   CREATE DATABASE sistema_distribuido;
   \c sistema_distribuido
   
   # Cargar schema (o ejecutar desde archivo)
   \i C:/ruta/al/schema.sql
   ```

### Configurar Firewall

#### Windows
```powershell
# Ejecutar como Administrador
New-NetFirewallRule -DisplayName "PostgreSQL" -Direction Inbound -Protocol TCP -LocalPort 5432 -Action Allow
```

#### Linux
```bash
sudo ufw allow 5432/tcp
```

### Verificar Conexión Remota

Desde otra máquina:
```bash
psql -h 192.168.1.100 -U postgres -d sistema_distribuido
```

---

## 🖥️ MÁQUINA 2: Servidor

### Preparación

1. Instalar Python 3.8+:
   - Windows: https://www.python.org/downloads/
   - Linux: `sudo apt install python3 python3-pip`

2. Crear carpeta del proyecto:
   ```bash
   mkdir servidor-distribuido
   cd servidor-distribuido
   ```

3. Copiar archivos necesarios:
   ```
   servidor-distribuido/
   ├── server.py
   ├── db_connection.py
   ├── config.json
   └── requirements.txt
   ```

4. Instalar dependencias:
   ```bash
   pip install psycopg2-binary
   ```

### Configurar `config.json`

```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555
    },
    "database": {
        "db_type": "postgresql",
        "host": "192.168.1.100",    ← IP de la Máquina 3
        "port": 5432,
        "database": "sistema_distribuido",
        "user": "postgres",
        "password": "admin123"
    }
}
```

### Configurar Firewall

#### Windows
```powershell
# Ejecutar como Administrador
New-NetFirewallRule -DisplayName "Servidor Python" -Direction Inbound -Protocol TCP -LocalPort 5555 -Action Allow
```

#### Linux
```bash
sudo ufw allow 5555/tcp
```

### Obtener IP de la Máquina

#### Windows
```powershell
ipconfig
# Buscar "Dirección IPv4"
```

#### Linux
```bash
ip addr show
# O
hostname -I
```

### Iniciar Servidor

```bash
python server.py
```

Deberías ver:
```
============================================================
🚀 SERVIDOR DISTRIBUIDO INICIADO
============================================================
📡 Escuchando en 0.0.0.0:5555
💾 Conectado a base de datos: POSTGRESQL
⏳ Esperando conexiones de clientes...
```

---

## 💻 MÁQUINA 1: Cliente

### Preparación

1. Instalar Python 3.8+ (igual que Máquina 2)

2. Crear carpeta del proyecto:
   ```bash
   mkdir cliente-distribuido
   cd cliente-distribuido
   ```

3. Copiar archivos:
   ```
   cliente-distribuido/
   ├── client.py
   └── config.json
   ```

### Configurar `config.json`

```json
{
    "server": {
        "host": "192.168.1.20",    ← IP de la Máquina 2 (Servidor)
        "port": 5555
    }
}
```

### Ejecutar Cliente

```bash
python client.py
```

Deberías ver:
```
✅ Conectado al servidor 192.168.1.20:5555

============================================================
     🏦 SISTEMA BANCARIO DISTRIBUIDO - CLIENTE
============================================================
1. 🔍 Consultar usuario por cédula
2. ➕ Agregar saldo
3. ➖ Disminuir saldo
4. 🚪 Salir
============================================================
```

---

## ✅ Prueba Completa del Sistema

### Paso 1: Verificar que todo esté corriendo
- ✅ Máquina 3: PostgreSQL activo
- ✅ Máquina 2: Servidor Python ejecutándose
- ✅ Máquina 1: Cliente conectado

### Paso 2: Consultar usuario
```
Selecciona una opción: 1
📋 Ingresa la cédula: 1234567890
```

Deberías ver los datos del usuario.

### Paso 3: Agregar saldo
```
Selecciona una opción: 2
📋 Ingresa la cédula: 1234567890
💵 Ingresa el monto a agregar: 1000
```

### Paso 4: Verificar en el servidor
El servidor mostrará:
```
📨 Petición de 192.168.1.10: consultar
📤 Respuesta enviada a 192.168.1.10

📨 Petición de 192.168.1.10: actualizar_saldo
✅ Saldo actualizado: $15000.50 → $16000.50
📤 Respuesta enviada a 192.168.1.10
```

---

## 🧪 Prueba de Concurrencia

### En la Máquina 1 (Cliente):

**Terminal 1:**
```bash
python client.py
```

**Terminal 2:**
```bash
python client.py
```

**Terminal 3:**
```bash
python client.py
```

### En el Servidor (Máquina 2):

Verás:
```
✅ Nuevo cliente conectado: 192.168.1.10:52341
👥 Clientes activos: 1

✅ Nuevo cliente conectado: 192.168.1.10:52342
👥 Clientes activos: 2

✅ Nuevo cliente conectado: 192.168.1.10:52343
👥 Clientes activos: 3
```

---

## 🎥 Preparación para la Demostración

### Checklist antes de presentar:

1. **Máquina 3 (BD)**
   - [ ] PostgreSQL instalado y configurado
   - [ ] Base de datos creada con datos de prueba
   - [ ] Acceso remoto habilitado
   - [ ] Firewall configurado

2. **Máquina 2 (Servidor)**
   - [ ] Python instalado
   - [ ] Dependencias instaladas
   - [ ] `config.json` con IP correcta de BD
   - [ ] Firewall configurado
   - [ ] Servidor ejecutándose

3. **Máquina 1 (Cliente)**
   - [ ] Python instalado
   - [ ] `config.json` con IP correcta del servidor
   - [ ] Cliente conectado al servidor

### Durante la demostración:

1. Mostrar que las 3 máquinas son diferentes (IPs diferentes)
2. Ejecutar consulta de usuario
3. Agregar saldo
4. Verificar cambio en BD directamente
5. Abrir 2-3 clientes simultáneos
6. Mostrar logs del servidor con múltiples conexiones

---

## 🐛 Solución de Problemas Comunes

### Error: "No se pudo conectar al servidor"
```
✅ Verificar que el servidor esté corriendo en Máquina 2
✅ Ping a la IP del servidor: ping 192.168.1.20
✅ Verificar firewall en Máquina 2
✅ Confirmar IP en config.json
```

### Error: "Error de conexión a base de datos"
```
✅ Verificar que PostgreSQL esté corriendo en Máquina 3
✅ Probar conexión: psql -h 192.168.1.100 -U postgres
✅ Verificar pg_hba.conf permite conexiones remotas
✅ Verificar firewall en Máquina 3
```

### Las máquinas no se ven entre sí
```
✅ Asegurar que estén en la misma red
✅ Verificar configuración de red (no usar VPN)
✅ Desactivar temporalmente antivirus/firewall para probar
```

---

## 📸 Capturas Recomendadas para Informe

1. **Arquitectura:**
   - Diagrama mostrando 3 máquinas con sus IPs

2. **Máquina 3:**
   - PostgreSQL corriendo
   - Query mostrando datos en la BD

3. **Máquina 2:**
   - Servidor iniciado
   - Logs de múltiples clientes conectados

4. **Máquina 1:**
   - Cliente ejecutando consulta
   - Cliente agregando/disminuyendo saldo

5. **Concurrencia:**
   - 3 ventanas de clientes abiertas
   - Servidor mostrando "Clientes activos: 3"

---

## ✅ Cumplimiento de Rúbrica

| Criterio | Estado | Evidencia |
|----------|--------|-----------|
| **Funcionalidad 100%** | ✅ | Consultas y actualizaciones funcionando |
| **Recursos en computadores distintos** | ✅ | Cliente (PC-1), Servidor (PC-2), BD (PC-3) |
| **Uso de sockets** | ✅ | `socket.socket()` en cliente y servidor |
| **Concurrencia (threads)** | ✅ | `threading.Thread()` para múltiples clientes |
| **Base de datos** | ✅ | PostgreSQL con tablas requeridas |
| **Demostrable** | ✅ | Sistema completamente funcional |

**Calificación esperada: 6 puntos (COMPLETO)** 🎉
