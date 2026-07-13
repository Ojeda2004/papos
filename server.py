from fastmcp import FastMCP

mcp = FastMCP("Servidor Demo")


@mcp.tool
def suma(a: int, b: int) -> int:
    """Suma dos números"""
    return a + b


@mcp.tool
def saludar(nombre: str) -> str:
    return f"Hola {nombre}"


if __name__ == "__main__":
    mcp.run()