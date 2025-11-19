# 🌐 GUÍA DE DESPLIEGUE DISTRIBUIDO
## Sistema Cliente-Servidor en Múltiples Máquinas

---

## 📋 **ARQUITECTURA DEL SISTEMA**

```
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│   MÁQUINA 1     │         │   MÁQUINA 2     │         │   MÁQUINA 3     │
│   (Cliente)     │────────▶│   (Servidor)    │────────▶│ (Base de Datos) │
│                 │         │                 │         │                 │
│  client.py      │         │  server.py      │         │  PostgreSQL     │
│  config.json    │         │  db_connection  │         │  Puerto 5432    │
└─────────────────┘         │  config.json    │         └─────────────────┘
                            └─────────────────┘
```

---

## 🖥️ **CONFIGURACIÓN DE TU MÁQUINA COMO SERVIDOR**

### **PASO 1: Obtener tu Dirección IP**

**En Windows PowerShell:**
```powershell
ipconfig
```

Busca en la salida:
```
Adaptador de Ethernet / Wi-Fi:
   Dirección IPv4. . . . . . . . . : 192.168.1.20  ← ESTA ES TU IP
```

**Anota esta IP**, será la IP del servidor que usarán los clientes.

---

### **PASO 2: Configurar el Firewall de Windows**

Debes permitir conexiones entrantes en el puerto **5555** (puerto del servidor):

1. **Abrir Firewall de Windows:**
   - Presiona `Windows + R`
   - Escribe: `wf.msc`
   - Enter

2. **Crear Regla de Entrada:**
   - Click en **"Reglas de entrada"** (panel izquierdo)
   - Click en **"Nueva regla..."** (panel derecho)
   - Selecciona: **"Puerto"** → Siguiente
   - Selecciona: **"TCP"**
   - Puertos locales específicos: **5555**
   - Siguiente → **"Permitir la conexión"**
   - Siguiente → Marcar todas las opciones (Dominio, Privado, Público)
   - Nombre: **"Sistema Distribuido - Servidor"**
   - Finalizar

3. **Crear Regla para PostgreSQL (Puerto 5432):**
   - Repetir el proceso anterior pero con puerto **5432**
   - Nombre: **"PostgreSQL - Sistema Distribuido"**

**Alternativa rápida por comando:**
```powershell
# Permitir puerto 5555 (Servidor)
netsh advfirewall firewall add rule name="Sistema Distribuido Servidor" dir=in action=allow protocol=TCP localport=5555

# Permitir puerto 5432 (PostgreSQL)
netsh advfirewall firewall add rule name="PostgreSQL Sistema Distribuido" dir=in action=allow protocol=TCP localport=5432
```

---

### **PASO 3: Configurar PostgreSQL para Conexiones Remotas**

#### **3.1 Editar postgresql.conf**

Ubicación: `C:\Program Files\PostgreSQL\17\data\postgresql.conf` (o versión 18)

Busca la línea:
```conf
#listen_addresses = 'localhost'
```

Cámbiala a:
```conf
listen_addresses = '*'
```

#### **3.2 Editar pg_hba.conf**

Ubicación: `C:\Program Files\PostgreSQL\17\data\pg_hba.conf`

Al final del archivo, agrega:
```conf
# Permitir conexiones desde cualquier IP (red local)
host    sistema_distribuido    postgres    0.0.0.0/0    md5
host    all                    postgres    192.168.1.0/24    md5
```

**Nota:** Cambia `192.168.1.0/24` por tu rango de red local.

#### **3.3 Reiniciar PostgreSQL**

**Opción 1 - Servicios de Windows:**
```powershell
# Detener
net stop postgresql-x64-17

# Iniciar
net start postgresql-x64-17
```

**Opción 2 - Interfaz Gráfica:**
- Windows + R → `services.msc`
- Buscar "postgresql-x64-17"
- Click derecho → Reiniciar

---

### **PASO 4: Configurar el Servidor**

Edita `config.json` en la máquina servidor:

```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555
    },
    "database": {
        "db_type": "postgresql",
        "host": "localhost",
        "port": 5432,
        "database": "sistema_distribuido",
        "user": "postgres",
        "password": "1234"
    }
}
```

**⚠️ IMPORTANTE:**
- `"host": "0.0.0.0"` → Permite conexiones desde cualquier IP
- `"host": "localhost"` en database → Porque PostgreSQL está en la misma máquina

---

### **PASO 5: Iniciar el Servidor**

```powershell
# Activar entorno virtual
C:/Users/romul/proyecto-distribuido/venv/Scripts/python.exe server/server.py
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

## 💻 **CONFIGURACIÓN DE MÁQUINAS CLIENTE**

### **PASO 1: Instalar Dependencias en Máquina Cliente**

```powershell
# Instalar Python (si no está instalado)
# Descargar desde: https://www.python.org/downloads/

# Crear carpeta del proyecto
mkdir C:\sistema-distribuido-cliente
cd C:\sistema-distribuido-cliente

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
venv\Scripts\activate

# Crear requirements.txt (NO necesita psycopg2, solo el cliente)
echo "" > requirements.txt
```

### **PASO 2: Copiar Archivos Necesarios al Cliente**

Desde tu máquina servidor, copia estos archivos a las máquinas cliente:

```
📁 sistema-distribuido-cliente/
├── client/
│   └── client.py
└── config.json
```

### **PASO 3: Configurar config.json en el Cliente**

En cada máquina cliente, edita `config.json`:

```json
{
    "server": {
        "host": "192.168.1.20",
        "port": 5555
    }
}
```

**⚠️ Reemplaza `192.168.1.20` con la IP REAL de tu máquina servidor** (la que obtuviste en el Paso 1).

---

### **PASO 4: Ejecutar el Cliente**

```powershell
python client/client.py
```

Deberías ver:
```
✅ Conectado al servidor 192.168.1.20:5555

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

---

## 🔧 **SOLUCIÓN DE PROBLEMAS**

### **❌ Error: "No se pudo conectar al servidor"**

**Causas posibles:**

1. **Firewall bloqueando:**
   ```powershell
   # Verificar reglas del firewall
   netsh advfirewall firewall show rule name="Sistema Distribuido Servidor"
   ```

2. **IP incorrecta:**
   - Verifica la IP del servidor con `ipconfig`
   - Asegúrate de usar la IP local (192.168.x.x), NO 127.0.0.1

3. **Servidor no está ejecutándose:**
   - Verifica que el servidor esté corriendo
   - Revisa que no haya errores en la terminal del servidor

4. **Puerto ocupado:**
   ```powershell
   # Verificar qué está usando el puerto 5555
   netstat -ano | findstr :5555
   ```

---

### **❌ Error: "No se pudo conectar a la base de datos"**

**Soluciones:**

1. **Verificar que PostgreSQL esté corriendo:**
   ```powershell
   sc query postgresql-x64-17
   ```

2. **Probar conexión local:**
   ```powershell
   psql -U postgres -d sistema_distribuido
   ```

3. **Verificar contraseña en config.json**

4. **Revisar pg_hba.conf** para permitir conexiones

---

### **🌐 Probar Conectividad desde Cliente**

**Ping al servidor:**
```powershell
ping 192.168.1.20
```

**Probar puerto del servidor:**
```powershell
Test-NetConnection -ComputerName 192.168.1.20 -Port 5555
```

Si `TcpTestSucceeded: True` → El servidor es accesible ✅

---

## 📊 **RESUMEN DE CONFIGURACIÓN**

### **TU MÁQUINA (Servidor + BD):**
| Componente | Configuración |
|------------|---------------|
| IP | `192.168.1.20` (ejemplo - usa tu IP real) |
| Servidor Python | `0.0.0.0:5555` |
| PostgreSQL | `localhost:5432` |
| Firewall | **Solo puerto 5555 abierto** |
| config.json | `"host": "localhost"` en database |
| Archivos | Todos: `server.py`, `client.py`, `db_connection.py`, `config.json` |

### **OTRAS MÁQUINAS (Solo Clientes):**
| Componente | Configuración |
|------------|---------------|
| IP | Cualquiera en la misma red |
| Conexión | `192.168.1.20:5555` (tu IP) |
| Archivos | **Solo `client.py` y `config.json`** |
| Dependencias | Solo Python (sin psycopg2) |
| Firewall | No necesita configuración |

---

## 🎯 **PRUEBA DE CONCURRENCIA**

Para demostrar que el sistema soporta múltiples clientes:

1. **Abre 3 terminales en máquinas diferentes** (o en la misma)
2. **Ejecuta el cliente en cada una:**
   ```powershell
   python client/client.py
   ```
3. **Realiza operaciones simultáneas** desde cada cliente
4. **Observa en el servidor** cómo se manejan las conexiones:
   ```
   ✅ Nuevo cliente conectado: 192.168.1.30:52341
   👥 Clientes activos: 1
   
   ✅ Nuevo cliente conectado: 192.168.1.40:52342
   👥 Clientes activos: 2
   
   📨 Petición de 192.168.1.30: consultar
   📨 Petición de 192.168.1.40: registrar
   ```

---

## 📝 **CONFIGURACIÓN PARA MÁQUINAS DISTRIBUIDAS**

### **⭐ OPCIÓN 1 (RECOMENDADA): Servidor + BD en TU PC, Clientes Remotos**

```
┌────────────────────────────┐
│   MÁQUINA 1: Cliente       │
│   IP: 192.168.1.10         │
│   Archivos:                │
│   - client.py              │
│   - config.json            │
└────────────────────────────┘
              │
              ▼
┌────────────────────────────┐
│   MÁQUINA 2: TU PC         │
│   IP: 192.168.1.20         │
│   ┌────────────────────┐   │
│   │ Servidor (Python)  │   │
│   │ - server.py        │   │
│   │ - db_connection.py │   │
│   │ - config.json      │   │
│   └─────────┬──────────┘   │
│             │              │
│   ┌─────────▼──────────┐   │
│   │ PostgreSQL         │   │
│   │ - puerto 5432      │   │
│   │ - sistema_dist...  │   │
│   └────────────────────┘   │
└────────────────────────────┘
              ▲
              │
┌─────────────┴──────────────┐
│   MÁQUINA 3: Cliente       │
│   IP: 192.168.1.30         │
│   Archivos:                │
│   - client.py              │
│   - config.json            │
└────────────────────────────┘
```

**✅ Config en TU PC (Servidor + BD):**
```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555
    },
    "database": {
        "db_type": "postgresql",
        "host": "localhost",
        "port": 5432,
        "database": "sistema_distribuido",
        "user": "postgres",
        "password": "1234"
    }
}
```

**✅ Config en Clientes (Otras máquinas):**
```json
{
    "server": {
        "host": "192.168.1.20",
        "port": 5555
    }
}
```

**⚠️ Reemplaza `192.168.1.20` con TU IP real**

---

### **OPCIÓN 2: Servidor y BD en Máquinas Separadas (Más Complejo)**

```
┌────────────────────────────┐
│   MÁQUINA 1: Cliente       │
│   IP: 192.168.1.10         │
│   Archivos:                │
│   - client.py              │
│   - config.json            │
└────────────────────────────┘
              │
              ▼
┌────────────────────────────┐
│   MÁQUINA 2: Servidor      │
│   IP: 192.168.1.20         │
│   Archivos:                │
│   - server.py              │
│   - db_connection.py       │
│   - config.json            │
└────────────────────────────┘
              │
              ▼
┌────────────────────────────┐
│   MÁQUINA 3: Base de Datos │
│   IP: 192.168.1.30         │
│   Software:                │
│   - PostgreSQL             │
│   - Base: sistema_dist...  │
└────────────────────────────┘
```

**Config en Servidor (Máquina 2):**
```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555
    },
    "database": {
        "db_type": "postgresql",
        "host": "192.168.1.30",
        "port": 5432,
        "database": "sistema_distribuido",
        "user": "postgres",
        "password": "1234"
    }
}
```

**Config en Cliente (Máquina 1):**
```json
{
    "server": {
        "host": "192.168.1.20",
        "port": 5555
    }
}
```

---

## 🔐 **RECOMENDACIONES DE SEGURIDAD**

1. **No usar en producción sin cifrado**
2. **Cambiar contraseña de PostgreSQL**
3. **Limitar IPs permitidas en firewall**
4. **Usar VPN para conexiones remotas**
5. **No exponer a Internet directamente**

---

## ✅ **CHECKLIST DE DESPLIEGUE**

### **Servidor:**
- [ ] IP del servidor anotada
- [ ] Firewall: Puerto 5555 abierto
- [ ] Firewall: Puerto 5432 abierto
- [ ] PostgreSQL configurado para conexiones remotas
- [ ] PostgreSQL reiniciado
- [ ] config.json con `"host": "0.0.0.0"`
- [ ] Base de datos creada y poblada
- [ ] Servidor Python corriendo

### **Cliente:**
- [ ] Python instalado
- [ ] client.py copiado
- [ ] config.json con IP correcta del servidor
- [ ] Conexión de red verificada (ping)
- [ ] Puerto 5555 accesible (Test-NetConnection)

---

## 📞 **COMANDOS DE DIAGNÓSTICO**

```powershell
# Ver IP de la máquina
ipconfig

# Probar conectividad
ping 192.168.1.20

# Probar puerto específico
Test-NetConnection -ComputerName 192.168.1.20 -Port 5555

# Ver puertos en uso
netstat -ano | findstr :5555

# Ver reglas de firewall
netsh advfirewall firewall show rule name=all | findstr 5555

# Estado de PostgreSQL
sc query postgresql-x64-17

# Verificar base de datos
psql -U postgres -d sistema_distribuido -c "SELECT COUNT(*) FROM usuarios;"
```

---

## 🎓 **PARA LA PRESENTACIÓN DEL EXAMEN**

1. **Demuestra la arquitectura distribuida:**
   - Muestra 3 máquinas diferentes
   - Muestra las IPs de cada una

2. **Ejecuta operaciones desde múltiples clientes:**
   - Abre 2-3 clientes simultáneos
   - Realiza operaciones concurrentes
   - Muestra el log del servidor

3. **Demuestra la persistencia:**
   - Registra un usuario desde Cliente 1
   - Consúltalo desde Cliente 2
   - Muestra que la BD guarda los cambios

4. **Muestra la concurrencia:**
   - Contador de clientes activos en el servidor
   - Múltiples operaciones procesándose

---

## 📚 **DOCUMENTACIÓN ADICIONAL**

- PostgreSQL Docs: https://www.postgresql.org/docs/
- Python Socket Programming: https://docs.python.org/3/library/socket.html
- Threading en Python: https://docs.python.org/3/library/threading.html

---

**¡Sistema listo para despliegue distribuido! 🚀**
