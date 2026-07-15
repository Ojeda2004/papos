# SERVIDOR MCP CON 3 MÉTODOS

import os                          # Nos permite leer variables del sistema operativo 
from dotenv import load_dotenv     # Función para cargar variables desde un archivo .env
from openai import OpenAI          # Librería de OpenAI, que también sirve para conectarnos a Groq

load_dotenv()  # Busca el archivo .env en la carpeta del proyecto y carga sus variables
               # (por ejemplo, GROQ_API_KEY) para que el programa pueda usarlas de forma segura,

import sqlite3  # Librería para trabajar con bases de datos SQLite (bases de datos que viven en un solo archivo)

from fastmcp import FastMCP  # FastMCP es la librería que nos permite crear un servidor MCP fácilmente
                              # MCP = Model Context Protocol, un estándar para que las IAs usen herramientas externas

# Creamos el servidor y le damos un nombre. Este nombre es solo una etiqueta para identificarlo.
mcp = FastMCP("Servidor Demo")


# HERRAMIENTA DE EJEMPLO 1: suma
# El decorador @mcp.tool convierte esta función normal de Python
@mcp.tool
def suma(a: int, b: int) -> int:
    """Suma dos números"""
    # Regresa el resultado de sumarlos
    return a + b


# HERRAMIENTA DE EJEMPLO 2: saludar
@mcp.tool
def saludar(nombre: str) -> str:
    """Saluda a un usuario por su nombre"""
    # f"Hola {nombre}" es un "f-string": permite insertar el valor
    # de una variable (nombre) directamente dentro de un texto
    return f"Hola {nombre}"


# MÉTODO 1 DE LA PRÁCTICA: crear_archivo
# Esta herramienta crea un archivo de texto plano en el disco
@mcp.tool
def crear_archivo(nombre_archivo: str, contenido: str) -> str:
    """Crea un archivo de texto con el contenido especificado."""
    try:
        # "w" significa "write" (escribir); si el archivo ya existe, lo sobreescribe
        with open(nombre_archivo, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)
        return f"Archivo '{nombre_archivo}' creado correctamente."
    except Exception as e:
        return f"Error: {str(e)}"


# FUNCIÓN AUXILIAR: inicializar_bd
# Esta función NO es una herramienta MCP (no tiene @mcp.tool),
def inicializar_bd():
    """Crea la base de datos y una tabla de ejemplo con datos si no existen todavía."""

    # Este archivo ES la base de datos completa
    conexion = sqlite3.connect("datos.db")

    # El "cursor" es como un "puntero" que usamos para enviar comandos SQL a la base de datos
    cursor = conexion.cursor()

    # Ejecutamos una instrucción SQL para crear la tabla "alumnos"
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- id único que se genera solo (1, 2, 3...)
            nombre TEXT NOT NULL,                  -- texto obligatorio (no puede quedar vacío)
            calificacion REAL                      -- número decimal (ej. 9.5)
        )
    """)

    # Contamos cuántas filas hay actualmente en la tabla
    cursor.execute("SELECT COUNT(*) FROM alumnos")

    if cursor.fetchone()[0] == 0:
        # Si la tabla está vacía (0 filas), insertamos 3 registros de ejemplo
        cursor.executemany(
            "INSERT INTO alumnos (nombre, calificacion) VALUES (?, ?)",
            [("Ana", 9.5), ("Luis", 8.2), ("Marta", 7.8)]
        )

    conexion.commit()  # Guarda los cambios de forma permanente en el archivo datos.db
    conexion.close()   # Cierra la conexión para liberar el archivo



# MÉTODO 2 DE LA PRÁCTICA: consultar_bd
# Esta herramienta permite a la IA ejecutar cualquier consulta SQL
@mcp.tool
def consultar_bd(consulta_sql: str) -> str:
    """Se conecta a la base de datos SQLite y ejecuta una consulta SQL (por ejemplo un SELECT)."""
    try:
        # Abrimos conexión a la misma base de datos que se creó en inicializar_bd()
        conexion = sqlite3.connect("datos.db")
        cursor = conexion.cursor()
        cursor.execute(consulta_sql)
        resultados = cursor.fetchall()
        conexion.close()  # Cerramos la conexión
        return f"Resultados: {resultados}"
    except Exception as e:
        # Si la consulta SQL tiene un error de sintaxis o la tabla no existe,
        # esto evita que el programa se caiga y en vez de eso avisa el error
        return f"Error: {str(e)}"


# MÉTODO 3 DE LA PRÁCTICA: preguntar_ia
# Esta herramienta envía un mensaje (prompt) a un modelo de IA
# alojado en Groq, y regresa la respuesta generada
@mcp.tool
def preguntar_ia(prompt: str) -> str:
    """Envía un prompt a la API de Groq y devuelve el texto generado por la IA."""
    try:
        # Creamos un "cliente" que sabe cómo hablar con la API de Groq.
        # Aunque usamos la librería "OpenAI", funciona porque Groq copió
        # el mismo formato de conexión que usa OpenAI (son "compatibles")
        cliente = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),          # Lee la clave secreta desde el archivo .env
            base_url="https://api.groq.com/openai/v1"   # Dirección del servidor de Groq al que nos conectamos
        )
        respuesta = cliente.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Nombre del modelo de IA que vamos a usar (disponible en Groq)
            messages=[{"role": "user", "content": prompt}]  # El mensaje que el "usuario" le envía a la IA
        )

        
        # solo el texto generado por la IA
        return respuesta.choices[0].message.content
    except Exception as e:
        # Si falla la conexión, la clave es inválida, o hay otro problema,
        # regresamos el error como texto en vez de que el programa truene
        return f"Error: {str(e)}"


# PUNTO DE ENTRADA DEL PROGRAMA
# Este bloque solo se ejecuta cuando corremos el archivo directamente
if __name__ == "__main__":
    inicializar_bd()  # Primero preparamos la base de datos (crea la tabla si no existe)
    mcp.run()          # Después arrancamos el servidor MCP, que queda escuchando
                       # peticiones IA conectada)