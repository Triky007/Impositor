"""
Utilidades para calcular el desperdicio de papel en trabajos de impresión.
Portado desde Imprenta con mejoras.
"""
from typing import Dict


def validar_margenes_seguridad(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    paginas_ancho: int,
    paginas_alto: int,
    sangrado: float = 3.0,
    pinzas: float = 10.0,
    margen_lateral: float = 5.0,
    margen_superior: float = 5.0,
    margen_inferior: float = 5.0,
    marcas_registro: bool = True,
    tiras_control: bool = True
) -> Dict:
    """
    Valida que las páginas (cropboxes con sangrado) no invadan áreas críticas.

    Reglas de validación:
    - ERROR: Las cropboxes NO deben exceder el ancho del pliego
    - ERROR: Las cropboxes NO deben invadir la zona de pinzas (parte inferior)
    - ERROR: Las cropboxes NO deben invadir la barra de color (parte superior, 10mm)
    """
    advertencias = []
    errores = []

    ancho_pagina_con_sangrado = ancho_pagina + (sangrado * 2)
    alto_pagina_con_sangrado = alto_pagina + (sangrado * 2)

    ancho_necesario = ancho_pagina_con_sangrado * paginas_ancho
    alto_necesario = alto_pagina_con_sangrado * paginas_alto

    if ancho_necesario > ancho_pliego:
        errores.append(
            f"Las páginas ({ancho_necesario:.1f}mm) exceden el ancho total del pliego ({ancho_pliego:.1f}mm)"
        )

    barra_color = 10.0
    alto_disponible_cropboxes = alto_pliego - pinzas - barra_color

    if alto_necesario > alto_pliego:
        errores.append(
            f"Las páginas ({alto_necesario:.1f}mm) exceden el alto total del pliego ({alto_pliego:.1f}mm)"
        )
    elif alto_necesario > alto_disponible_cropboxes:
        exceso = alto_necesario - alto_disponible_cropboxes
        errores.append(
            f"Las páginas invaden la zona de pinzas ({pinzas}mm) o barra de color ({barra_color}mm) por {exceso:.1f}mm"
        )

    holgura_ancho = ancho_pliego - ancho_necesario
    holgura_alto = alto_disponible_cropboxes - alto_necesario

    return {
        "valido": len(errores) == 0,
        "advertencias": advertencias,
        "errores": errores,
        "ancho_disponible": round(ancho_pliego, 2),
        "alto_disponible": round(alto_disponible_cropboxes, 2),
        "ancho_necesario": round(ancho_necesario, 2),
        "alto_necesario": round(alto_necesario, 2),
        "holgura_ancho": round(holgura_ancho, 2) if holgura_ancho >= 0 else 0,
        "holgura_alto": round(holgura_alto, 2) if holgura_alto >= 0 else 0,
        "zona_pinzas_mm": pinzas,
        "margenes_laterales_mm": margen_lateral * 2,
        "margenes_verticales_mm": margen_superior + margen_inferior
    }


def calcular_desperdicio_papel(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    paginas_ancho: int,
    paginas_alto: int,
    sangrado: float = 3.0,
    pinzas: float = 10.0,
    margen_lateral: float = 5.0,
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
