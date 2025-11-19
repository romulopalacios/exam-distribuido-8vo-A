# 📱 Guía para Clientes - Sistema Distribuido

## 🎯 Requisitos Mínimos

✅ Python 3.8 o superior  
❌ NO necesitas PostgreSQL  
❌ NO necesitas instalar librerías adicionales

---

## 📥 Paso 1: Descargar Archivos

Solo necesitas **2 archivos**:

```
📁 Tu carpeta:
├── client.py        ← Descargar del repositorio
└── config.json      ← Crear (instrucciones abajo)
```

---

## 📝 Paso 2: Crear config.json

Crea un archivo llamado `config.json` en la misma carpeta que `client.py`:

```json
{
    "server": {
        "host": "IP_DEL_SERVIDOR",
        "port": 5555
    }
}
```

**⚠️ Reemplaza `IP_DEL_SERVIDOR`** con la IP que te dio el compañero que corre el servidor.

**Ejemplo:**
```json
{
    "server": {
        "host": "192.168.1.20",
        "port": 5555
    }
}
```

---

## ▶️ Paso 3: Ejecutar el Cliente

```bash
python client/client.py
```

O en Windows, puedes hacer doble click en `client.py`

---

## 🎮 Paso 4: Usar el Sistema

Verás el menú:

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

### Prueba con estos usuarios de ejemplo:

| Cédula      | Nombre           |
|-------------|------------------|
| 1234567890  | Juan Carlos      |
| 0987654321  | Maria Elena      |
| 1122334455  | Pedro Antonio    |

---

## ❌ Problemas Comunes

### "No se pudo conectar al servidor"

**Solución:**
1. Verifica que la IP en `config.json` sea correcta
2. Pregunta al compañero servidor si ya está corriendo `server.py`
3. Asegúrate de estar en la **misma red** (mismo WiFi o LAN)
4. Prueba hacer ping: `ping IP_DEL_SERVIDOR`

### "Archivo config.json no encontrado"

**Solución:**
- Asegúrate de que `config.json` esté en la **misma carpeta** que `client.py`
- Verifica que el nombre sea exactamente `config.json` (sin espacios)

### "ModuleNotFoundError"

**Solución:**
- Si te pide alguna librería, instálala:
  ```bash
  pip install nombre_libreria
  ```
- Pero normalmente el cliente NO necesita librerías adicionales

---

## 🌐 Verificar Conexión

Antes de ejecutar el cliente, verifica que puedes alcanzar el servidor:

```bash
# Windows
ping IP_DEL_SERVIDOR

# Ejemplo
ping 192.168.1.20
```

Si recibes respuestas, ¡puedes conectarte! ✅

---

## 📞 Ayuda Adicional

- Si el servidor no responde, contacta al compañero que lo está corriendo
- Asegúrate de tener Python instalado: `python --version`
- Revisa que ambos estén en la misma red

---

## ✅ Checklist

- [ ] Python 3.8+ instalado
- [ ] Archivo `client.py` descargado
- [ ] Archivo `config.json` creado con IP correcta
- [ ] Mismo WiFi/Red que el servidor
- [ ] Ping al servidor exitoso
- [ ] Ejecutar `python client/client.py`

---

**¡Listo para conectarte! 🚀**
