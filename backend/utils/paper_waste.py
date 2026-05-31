"""
Utilidades para calcular el desperdicio de papel en trabajos de impresión.
Portado desde Imprenta con mejoras.

Zonas reservadas del pliego (offset):
┌──────────────────────────────────────────────┐
│← margen_lat                   margen_lat →│
│  ┌──────────────────────────────────────┐  │
│  │      BARRA DE COLOR / TIRA CONTROL   │  │
│  │              (10mm)                  │  │
│  ├──────────────────────────────────────┤  │
│  │                                      │  │
│  │        ZONA IMPRIMIBLE               │  │
│  │   (páginas + sangrado + medianiles)  │  │
│  │                                      │  │
│  ├──────────────────────────────────────┤  │
│  │          PINZAS / GARRA              │  │
│  │              (10mm)                  │  │
│  └──────────────────────────────────────┘  │
└──────────────────────────────────────────────┘

Las páginas (con su sangrado) NUNCA deben salirse de la ZONA IMPRIMIBLE.
"""
from typing import Dict


# =============================================================================
# CONSTANTES DE ZONAS RESERVADAS
# =============================================================================

DEFAULT_SANGRADO = 3.0           # mm de sangrado por lado
DEFAULT_PINZAS = 10.0            # mm zona de garra/pinza (borde de agarre)
DEFAULT_BARRA_COLOR = 10.0       # mm tira de control / barra de color
DEFAULT_MARGEN_LATERAL = 5.0     # mm margen lateral mínimo (marcas de corte/registro)
DEFAULT_MEDIANIL = 5.0           # mm entre páginas


def validar_margenes_seguridad(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    paginas_ancho: int,
    paginas_alto: int,
    sangrado: float = DEFAULT_SANGRADO,
    pinzas: float = DEFAULT_PINZAS,
    margen_lateral: float = DEFAULT_MARGEN_LATERAL,
    margen_superior: float = 5.0,
    margen_inferior: float = 5.0,
    marcas_registro: bool = True,
    tiras_control: bool = True,
    medianiles_verticales: list = None,
    medianiles_horizontales: list = None
) -> Dict:
    """
    Valida que las páginas (con sangrado y medianiles) NO invadan zonas reservadas.

    Zonas reservadas:
    - PINZAS (borde inferior): zona de garra de la máquina offset
    - BARRA DE COLOR (borde superior): tira de control de color
    - MÁRGENES LATERALES: espacio para marcas de corte y registro

    La zona imprimible es:
    - Ancho disponible = ancho_pliego - (margen_lateral × 2)
    - Alto disponible  = alto_pliego - pinzas - barra_color
    """
    advertencias = []
    errores = []

    ancho_pagina_con_sangrado = ancho_pagina + (sangrado * 2)
    alto_pagina_con_sangrado = alto_pagina + (sangrado * 2)

    # Sumar medianiles entre columnas y filas
    total_medianiles_v = sum(medianiles_verticales or []) if paginas_ancho > 1 else 0
    total_medianiles_h = sum(medianiles_horizontales or []) if paginas_alto > 1 else 0

    # Espacio que necesitan las páginas + sangrado + medianiles
    ancho_necesario = ancho_pagina_con_sangrado * paginas_ancho + total_medianiles_v
    alto_necesario = alto_pagina_con_sangrado * paginas_alto + total_medianiles_h

    # Zona imprimible: restar TODAS las zonas reservadas
    barra_color = DEFAULT_BARRA_COLOR if tiras_control else 0.0
    margen_lat = margen_lateral if marcas_registro else 0.0

    ancho_disponible = ancho_pliego - (margen_lat * 2)
    alto_disponible = alto_pliego - pinzas - barra_color

    # Validar ancho: páginas NO pueden exceder zona imprimible
    if ancho_necesario > ancho_disponible:
        errores.append(
            f"Las páginas ({ancho_necesario:.1f}mm) exceden el ancho imprimible "
            f"({ancho_disponible:.1f}mm = pliego {ancho_pliego:.0f}mm - "
            f"márgenes laterales {margen_lat * 2:.0f}mm)"
        )

    # Validar alto: páginas NO pueden invadir pinzas ni barra de color
    if alto_necesario > alto_disponible:
        exceso = alto_necesario - alto_disponible
        zonas = []
        if pinzas > 0:
            zonas.append(f"pinzas {pinzas:.0f}mm")
        if barra_color > 0:
            zonas.append(f"barra de color {barra_color:.0f}mm")
        errores.append(
            f"Las páginas ({alto_necesario:.1f}mm) exceden el alto imprimible "
            f"({alto_disponible:.1f}mm = pliego {alto_pliego:.0f}mm - "
            f"{' - '.join(zonas)}) por {exceso:.1f}mm"
        )

    holgura_ancho = ancho_disponible - ancho_necesario
    holgura_alto = alto_disponible - alto_necesario

    # Advertencias de holgura mínima
    if holgura_ancho >= 0 and holgura_ancho < 5:
        advertencias.append(
            f"Holgura lateral muy ajustada ({holgura_ancho:.1f}mm). "
            f"Puede causar problemas de registro."
        )
    if holgura_alto >= 0 and holgura_alto < 5:
        advertencias.append(
            f"Holgura vertical muy ajustada ({holgura_alto:.1f}mm). "
            f"Riesgo de invadir zona de pinzas."
        )

    return {
        "valido": len(errores) == 0,
        "advertencias": advertencias,
        "errores": errores,
        "ancho_pliego": round(ancho_pliego, 2),
        "alto_pliego": round(alto_pliego, 2),
        "ancho_disponible": round(ancho_disponible, 2),
        "alto_disponible": round(alto_disponible, 2),
        "ancho_necesario": round(ancho_necesario, 2),
        "alto_necesario": round(alto_necesario, 2),
        "holgura_ancho": round(max(0, holgura_ancho), 2),
        "holgura_alto": round(max(0, holgura_alto), 2),
        "zona_pinzas_mm": pinzas,
        "barra_color_mm": barra_color,
        "margenes_laterales_mm": margen_lat * 2,
    }


def calcular_desperdicio_papel(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    paginas_ancho: int,
    paginas_alto: int,
    sangrado: float = DEFAULT_SANGRADO,
    pinzas: float = DEFAULT_PINZAS,
    margen_lateral: float = DEFAULT_MARGEN_LATERAL,
    margen_superior: float = 5.0,
    margen_inferior: float = 5.0,
    marcas_registro: bool = True,
    tiras_control: bool = True
) -> Dict:
    """Calcula el desperdicio de papel y el área mínima necesaria para imprimir."""
    area_pliego = ancho_pliego * alto_pliego

    ancho_pagina_con_sangrado = ancho_pagina + (sangrado * 2)
    alto_pagina_con_sangrado = alto_pagina + (sangrado * 2)

    area_paginas = (ancho_pagina_con_sangrado * alto_pagina_con_sangrado) * paginas_ancho * paginas_alto
    area_pinzas = ancho_pliego * pinzas
    area_margenes_laterales = alto_pliego * margen_lateral * 2
    area_margen_superior = ancho_pliego * margen_superior
    area_margen_inferior = ancho_pliego * margen_inferior
    area_margenes = area_margenes_laterales + area_margen_superior + area_margen_inferior

    area_marcas = 0
    if marcas_registro:
        area_marcas += 4 * (20 * 20)
    if tiras_control:
        area_marcas += ancho_pliego * 10

    area_tecnica_ocupada = min(area_paginas + area_pinzas + area_margenes + area_marcas, area_pliego)
    area_producto_neto = (ancho_pagina * alto_pagina) * paginas_ancho * paginas_alto
    area_desperdiciada = area_pliego - area_producto_neto
    porcentaje_desperdicio = (area_desperdiciada / area_pliego) * 100
    porcentaje_aprovechamiento = 100 - porcentaje_desperdicio

    ancho_minimo = (ancho_pagina_con_sangrado * paginas_ancho) + (margen_lateral * 2)
    alto_minimo = (alto_pagina_con_sangrado * paginas_alto) + pinzas + margen_superior + margen_inferior

    if marcas_registro or tiras_control:
        ancho_minimo += 20
        alto_minimo += 20

    area_minima = ancho_minimo * alto_minimo

    recomendaciones = []
    pliego_optimo = area_minima <= area_pliego

    if not pliego_optimo:
        recomendaciones.append(
            f"El pliego actual ({ancho_pliego}x{alto_pliego}mm) es demasiado pequeño. "
            f"Se necesita al menos {ancho_minimo:.2f}x{alto_minimo:.2f}mm."
        )

    if porcentaje_desperdicio > 30:
        recomendaciones.append(
            f"Desperdicio significativo ({porcentaje_desperdicio:.2f}%). "
            f"Considere un pliego más pequeño o más páginas por pliego."
        )

    return {
        "area_pliego_mm2": area_pliego,
        "area_utilizada_mm2": area_producto_neto,
        "area_tecnica_ocupada_mm2": area_tecnica_ocupada,
        "area_desperdiciada_mm2": area_desperdiciada,
        "porcentaje_desperdicio": round(porcentaje_desperdicio, 2),
        "porcentaje_aprovechamiento": round(porcentaje_aprovechamiento, 2),
        "ancho_minimo_mm": round(ancho_minimo, 2),
        "alto_minimo_mm": round(alto_minimo, 2),
        "area_minima_mm2": round(area_minima, 2),
        "pliego_optimo": pliego_optimo,
        "area_paginas_mm2": round(area_paginas, 2),
        "area_producto_neto_mm2": round(area_producto_neto, 2),
        "recomendaciones": recomendaciones
    }
