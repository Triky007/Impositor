"""
Test de validación de imposición.
Verifica que las páginas NUNCA excedan la zona imprimible del pliego.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from utils.paper_waste import validar_margenes_seguridad
from services.imposition_engine import _calculate_max_fitting, validate_scheme_for_dimensions, get_validated_schemes

print("=" * 70)
print("TEST 1: Zona imprimible - A4 en pliego 700x1000mm")
print("=" * 70)

# Zonas reservadas: pinzas=10, barra_color=10, margen_lateral=5x2=10
# Ancho disponible = 700 - 10 = 690mm
# Alto disponible = 1000 - 10 - 10 = 980mm
result = validar_margenes_seguridad(
    ancho_pliego=700, alto_pliego=1000,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=2, paginas_alto=2,
    medianiles_verticales=[5], medianiles_horizontales=[5]
)
print(f"  2x2 A4 en 700x1000:")
print(f"    Valido: {result['valido']}")
print(f"    Ancho disponible: {result['ancho_disponible']}mm")
print(f"    Alto disponible: {result['alto_disponible']}mm")
print(f"    Ancho necesario: {result['ancho_necesario']}mm (2*(210+6)+5 = 437)")
print(f"    Alto necesario: {result['alto_necesario']}mm (2*(297+6)+5 = 611)")
print(f"    Holgura ancho: {result['holgura_ancho']}mm")
print(f"    Holgura alto: {result['holgura_alto']}mm")
assert result['valido'] == True, "ERROR: 2x2 A4 deberia caber en 700x1000"
assert result['ancho_disponible'] == 690.0, f"ERROR: ancho disponible deberia ser 690, got {result['ancho_disponible']}"
assert result['alto_disponible'] == 980.0, f"ERROR: alto disponible deberia ser 980, got {result['alto_disponible']}"
print("  PASS")

print()
print("=" * 70)
print("TEST 2: A4 en pliego 450x640mm (comprobacion ajustada)")
print("=" * 70)

# Ancho disponible = 450 - 10 = 440mm
# Alto disponible = 640 - 10 - 10 = 620mm
# A4 + sangrado = 216 x 303mm
# 2 col: 216*2 + 5 = 437mm <= 440mm OK
# 1 fila: 303mm <= 620mm OK
# 2 filas: 303*2 + 5 = 611mm <= 620mm OK

result_2x2 = validar_margenes_seguridad(
    ancho_pliego=450, alto_pliego=640,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=2, paginas_alto=2,
    medianiles_verticales=[5], medianiles_horizontales=[5]
)
print(f"  2x2 A4 en 450x640:")
print(f"    Valido: {result_2x2['valido']}")
print(f"    Ancho necesario: {result_2x2['ancho_necesario']}mm vs disponible {result_2x2['ancho_disponible']}mm")
print(f"    Alto necesario: {result_2x2['alto_necesario']}mm vs disponible {result_2x2['alto_disponible']}mm")
assert result_2x2['valido'] == True, "ERROR: 2x2 A4 deberia caber en 450x640"
print("  PASS")

# 3 columnas NO deberia caber: 216*3 + 10 = 658mm > 440mm
result_3x2 = validar_margenes_seguridad(
    ancho_pliego=450, alto_pliego=640,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=3, paginas_alto=2,
    medianiles_verticales=[5, 5], medianiles_horizontales=[5]
)
print(f"  3x2 A4 en 450x640:")
print(f"    Valido: {result_3x2['valido']} (debe ser False)")
print(f"    Errores: {result_3x2['errores']}")
assert result_3x2['valido'] == False, "ERROR: 3x2 A4 NO deberia caber en 450x640"
print("  PASS")

print()
print("=" * 70)
print("TEST 3: Max fitting calcula zona imprimible")
print("=" * 70)

max_cols, max_rows = _calculate_max_fitting(
    ancho_pliego=700, alto_pliego=1000,
    ancho_pagina=210, alto_pagina=297,
    pinzas=10.0, medianil=5.0, margen_lateral=5.0
)
print(f"  A4 en 700x1000: max {max_cols} cols x {max_rows} filas")
# Ancho disponible 690: (210+6)*3 + 5*2 = 658 <= 690 OK, (210+6)*4 + 5*3 = 879 > 690 NO
# Alto disponible 980: (297+6)*3 + 5*2 = 919 <= 980 OK, (297+6)*4 + 5*3 = 1227 > 980 NO
assert max_cols == 3, f"ERROR: deberian caber 3 cols, got {max_cols}"
assert max_rows == 3, f"ERROR: deberian caber 3 filas, got {max_rows}"
print(f"  3x3 = correcto")
print("  PASS")

max_cols2, max_rows2 = _calculate_max_fitting(
    ancho_pliego=520, alto_pliego=700,
    ancho_pagina=148.5, alto_pagina=210,
    pinzas=10.0, medianil=5.0, margen_lateral=5.0
)
print(f"  A5 en 520x700: max {max_cols2} cols x {max_rows2} filas")
# Ancho disponible 510: (148.5+6)*3 + 5*2 = 463.5+10 = 473.5 <= 510 OK
#                       (148.5+6)*4 + 5*3 = 618+15 = 633 > 510 NO  
# Alto disponible 680: (210+6)*3 + 5*2 = 648+10 = 658 <= 680 OK
#                      (210+6)*4 + 5*3 = 864+15 = 879 > 680 NO
assert max_cols2 == 3, f"ERROR: deberian caber 3 cols A5, got {max_cols2}"
assert max_rows2 == 3, f"ERROR: deberian caber 3 filas A5, got {max_rows2}"
print(f"  3x3 = correcto")
print("  PASS")

print()
print("=" * 70)
print("TEST 4: Paginas NUNCA en zona de pinzas o barra de color")
print("=" * 70)

# Caso limite: pagina que cabe exacto en alto del pliego pero NO en zona imprimible
# Pliego: 220x315mm, pagina A4 (210x297)
# Ancho disponible: 220 - 10 = 210mm. Pagina + sangrado: 216mm > 210mm -> NO cabe
result_tight = validar_margenes_seguridad(
    ancho_pliego=220, alto_pliego=315,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=1, paginas_alto=1
)
print(f"  A4 en 220x315:")
print(f"    Valido: {result_tight['valido']} (debe ser False)")
print(f"    Errores: {result_tight['errores']}")
assert result_tight['valido'] == False, "ERROR: A4 con sangrado 216mm NO cabe en ancho disponible 210mm"
print("  PASS")

# Caso: pagina cabe en ancho pero no en alto (invade pinzas)
# Pliego: 230x310mm. Ancho disp: 220. Alto disp: 310-10-10=290mm
# Pagina con sangrado: 216x303. Alto 303 > 290 -> NO cabe
result_pinzas = validar_margenes_seguridad(
    ancho_pliego=230, alto_pliego=310,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=1, paginas_alto=1
)
print(f"  A4 en 230x310:")
print(f"    Valido: {result_pinzas['valido']} (debe ser False)")
print(f"    Errores: {result_pinzas['errores']}")
assert result_pinzas['valido'] == False, "ERROR: A4 con sangrado alto 303mm NO cabe en alto disponible 290mm"
print("  PASS")

# Caso: ahora si cabe en todo
result_ok = validar_margenes_seguridad(
    ancho_pliego=230, alto_pliego=325,
    ancho_pagina=210, alto_pagina=297,
    paginas_ancho=1, paginas_alto=1
)
print(f"  A4 en 230x325:")
print(f"    Valido: {result_ok['valido']} (debe ser True)")
print(f"    Ancho disp: {result_ok['ancho_disponible']} >= necesario: {result_ok['ancho_necesario']}")
print(f"    Alto disp: {result_ok['alto_disponible']} >= necesario: {result_ok['alto_necesario']}")
assert result_ok['valido'] == True, "ERROR: A4 deberia caber en 230x325"
print("  PASS")

print()
print("=" * 70)
print("TEST 5: Aprovechamiento nunca > 100%")
print("=" * 70)

# Crear esquema fake tipo WorkAndTurn
wt_scheme = {
    'id': 'TEST_WT', 'name': 'Test WT',
    'cols': 2, 'rows': 2,
    'pages_per_sheet': 8,
    'layout_rotated': False,
    'work_style': 'WorkAndTurn',
    'config': {
        'sangrado': 3, 'pinzas': 10,
        'medianiles_verticales': [5],
        'medianiles_horizontales': [5],
        'work_style': 'WorkAndTurn'
    },
    'page_layout': {'front': [[8,1],[5,4]], 'back': [[6,3],[7,2]]}
}

valido, info, aprov = validate_scheme_for_dimensions(
    scheme=wt_scheme,
    ancho_pliego=700, alto_pliego=1000,
    ancho_pagina=210, alto_pagina=297
)
print(f"  WorkAndTurn 2x2 A4 en 700x1000: aprov={aprov:.1f}%")
assert aprov <= 100.0, f"ERROR: aprovechamiento {aprov}% supera 100%"
print("  PASS")

print()
print("=" * 70)
print("TODOS LOS TESTS PASARON")
print("=" * 70)
