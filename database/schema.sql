-- ============================================
-- SCHEMA DE BASE DE DATOS - SISTEMA DISTRIBUIDO
-- ============================================
-- Compatible con: PostgreSQL, MySQL, MariaDB
-- ============================================

-- Eliminar tabla si existe (para reiniciar)
DROP TABLE IF EXISTS usuarios;

-- Crear tabla de usuarios
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    cedula VARCHAR(20) UNIQUE NOT NULL,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    saldo DECIMAL(12, 2) DEFAULT 0.00,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Crear índice para búsquedas rápidas por cédula
CREATE INDEX idx_cedula ON usuarios(cedula);

-- Insertar datos de prueba
INSERT INTO usuarios (cedula, nombres, apellidos, saldo) VALUES
    ('1234567890', 'Juan Carlos', 'Perez Gonzalez', 15000.50),
    ('0987654321', 'Maria Elena', 'Rodriguez Lopez', 25300.75),
    ('1122334455', 'Pedro Antonio', 'Martinez Silva', 8500.00),
    ('5544332211', 'Ana Lucia', 'Garcia Morales', 42000.25),
    ('6677889900', 'Luis Fernando', 'Hernandez Cruz', 12750.80);

-- Verificar datos insertados
SELECT * FROM usuarios;
