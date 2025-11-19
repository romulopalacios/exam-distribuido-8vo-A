# 🚀 Inicio Rápido para Compañeros

## 📥 Clonar el Repositorio

```bash
git clone [URL_DEL_REPOSITORIO]
cd proyecto-distribuido
```

## ⚙️ Configuración para CLIENTES (Tus Compañeros)

### 1. Instalar Python 3.8+
Descargar desde: https://www.python.org/downloads/

### 2. Solo necesitan estos archivos:
```
📁 Copiar del repositorio:
├── client/
│   └── client.py
└── config.json (solo sección server)
```

**⚠️ NO NECESITAN:**
- ❌ PostgreSQL
- ❌ Crear base de datos
- ❌ server.py
- ❌ db_connection.py
- ❌ psycopg2-binary

### 3. Crear config.json

Crear un archivo `config.json` con SOLO esta parte:

```json
{
    "server": {
        "host": "TU_IP_AQUI",
        "port": 5555
    }
}
```

**Reemplaza `TU_IP_AQUI`** con la IP del servidor (la tuya).

### 4. Ejecutar el Cliente
```bash
python client/client.py
```

¡Listo! Tus compañeros ya pueden conectarse. ✅

---

## ⚙️ Configuración para SERVIDOR (Solo TÚ)

Si eres el que va a correr el servidor:

### 1. Instalar Python 3.8+

### 2. Instalar dependencias
```bash
pip install psycopg2-binary
```

### 3. Instalar y configurar PostgreSQL
- Windows: https://www.postgresql.org/download/windows/

### 4. Crear base de datos
```bash
psql -U postgres -c "CREATE DATABASE sistema_distribuido WITH ENCODING 'UTF8';"
psql -U postgres -d sistema_distribuido -f database/schema.sql
```

### 5. Configurar config.json (completo)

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
        "password": "TU_CONTRASEÑA"
    }
}
```

### 6. Abrir puerto en firewall
```powershell
netsh advfirewall firewall add rule name="Sistema Distribuido" dir=in action=allow protocol=TCP localport=5555
```

### 7. Obtener tu IP
```bash
ipconfig  # Windows
```
Busca tu IPv4 (ej: 192.168.1.20) y compártela con tus compañeros.

## ▶️ Ejecutar el Sistema

### Si eres CLIENTE (Compañeros):
```bash
python client/client.py
```

### Si eres SERVIDOR (Tú):
```bash
# Terminal 1 - Servidor
python server/server.py

# Terminal 2 - Cliente (opcional, para probar localmente)
python client/client.py
```

## 📋 Resumen para Compartir con Compañeros

**Instrucciones cortas:**

1. Descarga solo: `client.py`
2. Crea `config.json`:
   ```json
   {
       "server": {
           "host": "192.168.1.XX",
           "port": 5555
       }
   }
   ```
3. Ejecuta: `python client/client.py`

**¡Eso es todo!** No necesitan base de datos ni instalar nada más.

## 📚 Documentación Completa

- **README.md** - Documentación completa del proyecto
- **GUIA_DESPLIEGUE_DISTRIBUIDO.md** - Guía para despliegue en múltiples máquinas

## ❓ Problemas Comunes

### "No se pudo conectar a la base de datos"
- Verifica que PostgreSQL esté corriendo
- Revisa la contraseña en `config.json`
- Confirma que la base de datos `sistema_distribuido` existe

### "No se pudo conectar al servidor"
- Verifica que el servidor esté ejecutándose
- Confirma la IP en `config.json`
- Revisa el firewall

## 🎓 Datos de Prueba

El sistema incluye 5 usuarios pre-cargados. Puedes usar cédula `1234567890` para pruebas.

---

**¿Necesitas ayuda?** Revisa README.md o pregunta al equipo.
