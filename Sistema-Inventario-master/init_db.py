import sqlite3
import os

DB_NAME = "inventario_general.db"

def inicializar_base_datos():
    print(f"=== Iniciando Fase 2: Configuración de Base de Datos ===")
    
    # Conectar a la base de datos (se creará si no existe)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Eliminar la estructura provisional anterior para evitar conflictos
    print("[1/3] Eliminando tabla provisional 'inventario' (si existe)...")
    cursor.execute("DROP TABLE IF EXISTS inventario;")
    
    # 2. Crear la nueva tabla con las 46 columnas oficiales exactas
    print("[2/3] Creando tabla oficial 'inventario' con las 46 columnas de la matriz...")
    schema = """
    CREATE TABLE inventario (
        "Código del Bien" TEXT PRIMARY KEY,
        "Código Anterior" TEXT,
        "Identificador" TEXT,
        "Nro de Acta/ Nro de Matriz" TEXT,
        "(BLD) o (BCA)" TEXT,
        "Bien" TEXT,
        "Serie/ Identificación" TEXT,
        "Modelo/ Características" TEXT,
        "Marca/ Otros" TEXT,
        "Crítico" TEXT,
        "Moneda" TEXT,
        "Valor de Compra" REAL,
        "Recompra" TEXT,
        "Color" TEXT,
        "Material" TEXT,
        "Dimensiones" TEXT,
        "Condición del Bien" TEXT,
        "Habilitado" TEXT,
        "Estado Bien" TEXT,
        "Id Bodega" INTEGER,
        "Bodega" TEXT,
        "Id Ubicación" INTEGER,
        "Ubicación de Bodega" TEXT,
        "Nro de Cédula/ RUC" TEXT,
        "Custodio Actual" TEXT,
        "Custodio Activo" TEXT,
        "Origen del Ingreso" TEXT,
        "Tipo de Ingreso" TEXT,
        "Nro de Compromiso" TEXT,
        "Estado del Acta" TEXT,
        "Contabilizado del Acta" TEXT,
        "Contabilizado del Bien" TEXT,
        "Descripción" TEXT,
        "Item/ Renglón" TEXT,
        "Cuenta Contable" TEXT,
        "Depreciable" TEXT,
        "Fecha de Creación" TEXT,
        "Fecha de Ingreso" TEXT,
        "Fecha Última Depreciación" TEXT,
        "Vida Útil" INTEGER,
        "Fecha Término Depreciación" TEXT,
        "Valor Contable" REAL,
        "Valor Residual" REAL,
        "Valor en Libros" REAL,
        "Valor Depreciación Acumulada" REAL,
        "Comodato" TEXT
    );
    """
    cursor.execute(schema)
    
    # Confirmar cambios
    conn.commit()
    conn.close()
    print("[3/3] ¡Base de datos inicializada con éxito! Está completamente vacía y lista.")
    print("=========================================================")

if __name__ == "__main__":
    inicializar_base_datos()