"""
Motor de cálculo de imposición para Impositor.

Incluye:
1. Validación de esquemas contra dimensiones de pliego/página
2. Selección GREEDY (como Imprenta)
3. Selección con PROGRAMACIÓN DINÁMICA (optimización avanzada)
4. Cálculo de costes y tiempos
"""
import math
from typing import List, Dict, Any, Optional, Tuple

from utils.logger import log_info, log_error
from utils.paper_waste import validar_margenes_seguridad
from services.scheme_service import list_schemes, get_scheme


# =============================================================================
# VALIDACIÓN DE ESQUEMAS
# =============================================================================

def validate_scheme_for_dimensions(
    scheme: Dict[str, Any],
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    machine_type: Optional[str] = None
) -> Tuple[bool, Dict[str, Any], float]:
    """
    Valida si un esquema es compatible con las dimensiones dadas.
    Returns: (es_valido, info_validacion, aprovechamiento)
    """
    try:
        layout_rotated = scheme.get('layout_rotated', False)
        ancho_pagina_val = alto_pagina if layout_rotated else ancho_pagina
        alto_pagina_val = ancho_pagina if layout_rotated else alto_pagina

        work_style = scheme.get('work_style', 'SheetWork')
        config = scheme.get('config', {}) or {}
        if isinstance(config, dict):
            work_style = config.get('work_style', work_style)

        paginas_ancho_val = scheme['cols']
        paginas_alto_val = scheme['rows']

        is_digital = machine_type == 'Digital' if machine_type else False
        pinzas = 0.0 if is_digital else 10.0
        tiras_control = not is_digital

        # Extraer medianiles del config del esquema
        medianiles_verticales = config.get('medianiles_verticales', [])
        medianiles_horizontales = config.get('medianiles_horizontales', [])

        # Si no hay medianiles definidos, usar default de 5mm entre cada col/fila
        if not medianiles_verticales and paginas_ancho_val > 1:
            medianiles_verticales = [5.0] * (paginas_ancho_val - 1)
        if not medianiles_horizontales and paginas_alto_val > 1:
            medianiles_horizontales = [5.0] * (paginas_alto_val - 1)

        validacion = validar_margenes_seguridad(
            ancho_pliego=ancho_pliego,
            alto_pliego=alto_pliego,
            ancho_pagina=ancho_pagina_val,
            alto_pagina=alto_pagina_val,
            paginas_ancho=paginas_ancho_val,
            paginas_alto=paginas_alto_val,
            pinzas=pinzas,
            tiras_control=tiras_control,
            medianiles_verticales=medianiles_verticales,
            medianiles_horizontales=medianiles_horizontales
        )

        # Aprovechamiento = cobertura física de una cara del pliego
        # (nunca puede superar 100%, no multiplicar por 2 en WorkAndTurn)
        area_pliego = ancho_pliego * alto_pliego
        area_pagina = ancho_pagina_val * alto_pagina_val
        paginas_por_cara = scheme['cols'] * scheme['rows']
        area_utilizada = area_pagina * paginas_por_cara

        aprovechamiento = min((area_utilizada / area_pliego) * 100, 100.0) if area_pliego > 0 else 0
        es_valido = not validacion.get('errores')

        return es_valido, validacion, aprovechamiento

    except Exception as e:
        log_error(f"Error al validar esquema {scheme.get('name', 'unknown')}: {str(e)}")
        return False, {'errores': [str(e)]}, 0.0


def _calculate_max_fitting(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    sangrado: float = 3.0,
    pinzas: float = 10.0,
    barra_color: float = 10.0,
    medianil: float = 5.0,
    margen_lateral: float = 5.0
) -> Tuple[int, int]:
    """
    Calcula el máximo de columnas y filas de páginas que caben en la ZONA
    IMPRIMIBLE del pliego (descontando zonas reservadas).

    Zonas reservadas:
    - Laterales: margen_lateral × 2 (marcas de corte/registro)
    - Inferior: pinzas (garra de la máquina)
    - Superior: barra_color (tira de control)

    Returns: (max_cols, max_rows)
    """
    ancho_pagina_con_sangrado = ancho_pagina + (sangrado * 2)
    alto_pagina_con_sangrado = alto_pagina + (sangrado * 2)

    # Zona imprimible = pliego - zonas reservadas
    ancho_disponible = ancho_pliego - (margen_lateral * 2)
    alto_disponible = alto_pliego - pinzas - barra_color

    if ancho_pagina_con_sangrado <= 0 or alto_pagina_con_sangrado <= 0:
        return 0, 0

    # Verificar que al menos 1 página cabe
    if ancho_pagina_con_sangrado > ancho_disponible:
        return 0, 0
    if alto_pagina_con_sangrado > alto_disponible:
        return 0, 0

    # Calcular máximo de columnas que caben en el ancho disponible
    # n páginas + (n-1) medianiles ≤ ancho_disponible
    max_cols = 1
    while (max_cols + 1) * ancho_pagina_con_sangrado + max_cols * medianil <= ancho_disponible:
        max_cols += 1

    # Calcular máximo de filas que caben en el alto disponible
    max_rows = 1
    while (max_rows + 1) * alto_pagina_con_sangrado + max_rows * medianil <= alto_disponible:
        max_rows += 1

    return max_cols, max_rows


CALLE_BETWEEN_COPIES = 10.0  # mm de separación entre esquemas clonados


def _calculate_copies_on_sheet(
    ancho_pliego: float,
    alto_pliego: float,
    block_width: float,
    block_height: float,
    pinzas: float = 10.0,
    barra_color: float = 10.0,
    margen_lateral: float = 5.0,
    calle: float = CALLE_BETWEEN_COPIES
) -> Tuple[int, int, int]:
    """
    Calcula cuántas copias de un bloque de esquema caben en el pliego.
    Returns: (copies_h, copies_v, total_copies)
    """
    available_width = ancho_pliego - 2 * margen_lateral
    available_height = alto_pliego - pinzas - barra_color

    if block_width <= 0 or block_height <= 0:
        return 1, 1, 1

    # n copias necesitan: n * block + (n-1) * calle <= available
    copies_h = max(1, int((available_width + calle) / (block_width + calle)))
    copies_v = max(1, int((available_height + calle) / (block_height + calle)))

    # Verificar que realmente caben
    while copies_h > 1 and copies_h * block_width + (copies_h - 1) * calle > available_width:
        copies_h -= 1
    while copies_v > 1 and copies_v * block_height + (copies_v - 1) * calle > available_height:
        copies_v -= 1

    return copies_h, copies_v, copies_h * copies_v


def _calculate_block_dimensions(
    ancho_pagina: float, alto_pagina: float,
    cols: int, rows: int,
    sangrado: float = 3.0,
    medianiles_v: list = None, medianiles_h: list = None
) -> Tuple[float, float]:
    """Calcula las dimensiones de un bloque de esquema (ancho, alto) en mm."""
    mv = medianiles_v or ([5.0] * (cols - 1) if cols > 1 else [])
    mh = medianiles_h or ([5.0] * (rows - 1) if rows > 1 else [])
    block_w = (ancho_pagina + sangrado * 2) * cols + sum(mv)
    block_h = (alto_pagina + sangrado * 2) * rows + sum(mh)
    return block_w, block_h


def _generate_sequential_layout(cols: int, rows: int, work_style: str) -> Dict[str, list]:
    """
    Genera un page_layout secuencial para un layout cols×rows.

    Para SheetWork: front y back con numeración estándar de imposición.
    Para FlatWork: solo front.
    """
    pages_per_side = cols * rows

    if work_style == 'FlatWork':
        front = []
        page_num = 1
        for r in range(rows):
            row_pages = []
            for c in range(cols):
                row_pages.append(page_num)
                page_num += 1
            front.append(row_pages)
        return {"front": front}

    # SheetWork / WorkAndTurn / Perfecting: front + back
    total_pages = pages_per_side * 2
    front = []
    back = []

    # Usar numeración estándar de imposición CIP4:
    # En cada fila: la suma de front[r][c] + back[r][c] = total_pages + 1
    for r in range(rows):
        front_row = []
        back_row = []
        for c in range(cols):
            idx = r * cols + c
            # Alternar par/impar para reproducir el patrón CIP4
            if (r + c) % 2 == 0:
                front_page = total_pages - idx
                back_page = idx + 1
            else:
                front_page = idx + 1
                back_page = total_pages - idx
            front_row.append(front_page)
            back_row.append(back_page)
        front.append(front_row)
        back.append(back_row)

    return {"front": front, "back": back}


def get_validated_schemes(
    ancho_pliego: float,
    alto_pliego: float,
    ancho_pagina: float,
    alto_pagina: float,
    machine_type: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Obtiene todos los esquemas validados para las dimensiones dadas.

    1. Valida los esquemas del catálogo
    2. Calcula dinámicamente layouts adicionales que caben pero no están en el catálogo
    """
    all_schemes = list_schemes()
    all_schemes = [s for s in all_schemes if s.get('auto', True)]

    log_info(f"📋 Evaluando {len(all_schemes)} esquemas del catálogo")

    validated = []
    existing_layouts = set()  # Para rastrear qué layouts ya tenemos

    for scheme in all_schemes:
        # Probar AMBAS orientaciones de página (normal y rotada 90°)
        best_result = None

        for try_rotated in [False, True]:
            ap = alto_pagina if try_rotated else ancho_pagina
            hp = ancho_pagina if try_rotated else alto_pagina

            # Crear copia del esquema con la rotación forzada
            scheme_try = dict(scheme)
            scheme_try['layout_rotated'] = try_rotated

            es_valido, validacion, aprovechamiento = validate_scheme_for_dimensions(
                scheme=scheme_try,
                ancho_pliego=ancho_pliego,
                alto_pliego=alto_pliego,
                ancho_pagina=ancho_pagina,
                alto_pagina=alto_pagina,
                machine_type=machine_type
            )

            if es_valido:
                if best_result is None or aprovechamiento > best_result['aprovechamiento']:
                    best_result = {
                        'es_valido': True,
                        'aprovechamiento': aprovechamiento,
                        'layout_rotated': try_rotated,
                    }

        if best_result:
            work_style = scheme.get('work_style', 'SheetWork')
            if isinstance(scheme.get('config'), dict):
                work_style = scheme['config'].get('work_style', work_style)

            rotated = best_result['layout_rotated']
            name_suffix = ' [R]' if rotated else ''

            # Calcular copias del esquema en el pliego (step-up)
            conf = scheme.get('config', {}) or {}
            mv = conf.get('medianiles_verticales', [])
            mh = conf.get('medianiles_horizontales', [])
            ap_eff = alto_pagina if rotated else ancho_pagina
            hp_eff = ancho_pagina if rotated else alto_pagina
            block_w, block_h = _calculate_block_dimensions(
                ap_eff, hp_eff, scheme['cols'], scheme['rows'],
                sangrado=3.0, medianiles_v=mv, medianiles_h=mh
            )
            is_dig = machine_type == 'Digital' if machine_type else False
            copies_h, copies_v, copies_total = _calculate_copies_on_sheet(
                ancho_pliego, alto_pliego, block_w, block_h,
                pinzas=0.0 if is_dig else 10.0
            )

            validated.append({
                'id': scheme['id'],
                'name': scheme['name'] + name_suffix,
                'xmf': scheme.get('xmf') or scheme['name'],
                'pages_per_sheet': scheme['pages_per_sheet'],
                'aprovechamiento': best_result['aprovechamiento'],
                'cols': scheme['cols'],
                'rows': scheme['rows'],
                'layout_rotated': rotated,
                'config': scheme.get('config', {}),
                'page_layout': scheme.get('page_layout', {}),
                'page_rotations': scheme.get('page_rotations'),
                'work_style': work_style,
                'copies_h': copies_h,
                'copies_v': copies_v,
                'copies_on_sheet': copies_total,
            })
            existing_layouts.add((scheme['cols'], scheme['rows'], work_style))
            copies_str = f" ×{copies_total}" if copies_total > 1 else ""
            log_info(f"  ✅ {scheme['name']}{name_suffix}: {scheme['pages_per_sheet']} pág/pliego, {best_result['aprovechamiento']:.1f}%{copies_str}")
        else:
            log_info(f"  ❌ {scheme['name']}: no cabe en ninguna orientación")

    # Generar dinámicamente esquemas adicionales que caben
    is_digital = machine_type == 'Digital' if machine_type else False
    pinzas = 0.0 if is_digital else 10.0
    medianil = 5.0

    # Probar orientación normal y rotada
    for rotated, ap, hp in [(False, ancho_pagina, alto_pagina), (True, alto_pagina, ancho_pagina)]:
        max_cols, max_rows = _calculate_max_fitting(
            ancho_pliego=ancho_pliego,
            alto_pliego=alto_pliego,
            ancho_pagina=ap,
            alto_pagina=hp,
            pinzas=pinzas,
            medianil=medianil
        )

        if max_cols <= 0 or max_rows <= 0:
            continue

        for work_style_gen in ['SheetWork']:
            for cols in range(1, max_cols + 1):
                for rows in range(1, max_rows + 1):
                    layout_key = (cols, rows, work_style_gen)
                    if layout_key in existing_layouts:
                        continue

                    # Calcular pages_per_sheet
                    pages_per_side = cols * rows
                    if work_style_gen == 'FlatWork':
                        pps = pages_per_side
                    else:
                        pps = pages_per_side * 2

                    # Solo generar si da un pps > 0 y único
                    if pps <= 0:
                        continue

                    # Generar medianiles para validación
                    med_v = [medianil] * (cols - 1) if cols > 1 else []
                    med_h = [medianil] * (rows - 1) if rows > 1 else []

                    # Verificar que realmente cabe en la zona imprimible
                    ancho_pagina_con_sangrado = ap + 6  # sangrado 3mm × 2
                    alto_pagina_con_sangrado = hp + 6
                    barra_color = 10.0
                    margen_lat = 5.0
                    ancho_disponible = ancho_pliego - (margen_lat * 2)
                    alto_disponible = alto_pliego - pinzas - barra_color

                    ancho_necesario = ancho_pagina_con_sangrado * cols + sum(med_v)
                    alto_necesario = alto_pagina_con_sangrado * rows + sum(med_h)

                    if ancho_necesario > ancho_disponible or alto_necesario > alto_disponible:
                        continue

                    # Aprovechamiento = cobertura de una cara (max 100%)
                    area_pliego = ancho_pliego * alto_pliego
                    area_utilizada = ap * hp * pages_per_side
                    aprovechamiento = min((area_utilizada / area_pliego * 100), 100.0) if area_pliego > 0 else 0

                    # Generar layout
                    page_layout = _generate_sequential_layout(cols, rows, work_style_gen)

                    rotated_suffix = "_R" if rotated else ""
                    dyn_id = f"DYN_{cols}x{rows}_{work_style_gen}{rotated_suffix}"
                    dyn_name = f"{pps}-UP {cols}×{rows}"
                    if work_style_gen != 'SheetWork':
                        dyn_name += f" ({work_style_gen})"
                    if rotated:
                        dyn_name += " [R]"

                    # Calcular copias del esquema dinámico en el pliego
                    dyn_block_w, dyn_block_h = _calculate_block_dimensions(
                        ap, hp, cols, rows, sangrado=3.0,
                        medianiles_v=med_v, medianiles_h=med_h
                    )
                    dyn_copies_h, dyn_copies_v, dyn_copies_total = _calculate_copies_on_sheet(
                        ancho_pliego, alto_pliego, dyn_block_w, dyn_block_h,
                        pinzas=pinzas
                    )

                    validated.append({
                        'id': dyn_id,
                        'name': dyn_name,
                        'xmf': dyn_name,
                        'pages_per_sheet': pps,
                        'aprovechamiento': aprovechamiento,
                        'cols': cols,
                        'rows': rows,
                        'layout_rotated': rotated,
                        'config': {
                            'sangrado': 3, 'pinzas': pinzas,
                            'medianiles_verticales': med_v,
                            'medianiles_horizontales': med_h,
                            'work_style': work_style_gen
                        },
                        'page_layout': page_layout,
                        'page_rotations': None,
                        'work_style': work_style_gen,
                        'copies_h': dyn_copies_h,
                        'copies_v': dyn_copies_v,
                        'copies_on_sheet': dyn_copies_total,
                    })
                    existing_layouts.add(layout_key)

    log_info(f"✅ {len(validated)} esquemas válidos en total (catálogo + dinámicos)")
    return validated


# =============================================================================
# SELECCIÓN GREEDY (como Imprenta)
# =============================================================================

def _select_greedy(
    validated_schemes: List[Dict[str, Any]],
    num_paginas: int
) -> Dict[str, Any]:
    """Selección greedy: usa el esquema más grande que quepa."""
    paginas_restantes = num_paginas
    selected_scheme_ids = []
    scheme_counts = {}

    while paginas_restantes > 0 and validated_schemes:
        selected = None
        for scheme in validated_schemes:
            if scheme['pages_per_sheet'] <= paginas_restantes:
                selected = scheme
                break

        if not selected:
            selected = validated_schemes[-1]

        scheme_id = selected['id']
        selected_scheme_ids.append(scheme_id)
        scheme_counts[scheme_id] = scheme_counts.get(scheme_id, 0) + 1
        paginas_restantes -= selected['pages_per_sheet']

    return {
        'selected_scheme_ids': selected_scheme_ids,
        'scheme_counts': scheme_counts,
        'method': 'greedy'
    }


# =============================================================================
# SELECCIÓN CON PROGRAMACIÓN DINÁMICA (optimización avanzada)
# =============================================================================

def _select_dynamic_programming(
    validated_schemes: List[Dict[str, Any]],
    num_paginas: int
) -> Dict[str, Any]:
    """
    Selección óptima usando programación dinámica.

    Minimiza el número total de páginas vacías (desperdicio) encontrando
    la combinación de esquemas que cubre exactamente o con el mínimo exceso
    todas las páginas requeridas.

    Es equivalente al problema de "cambio de monedas" (coin change) donde:
    - Las "monedas" son los pages_per_sheet de cada esquema
    - El "target" es num_paginas
    - Queremos minimizar el exceso (overshoot)
    """
    # Obtener valores únicos de pages_per_sheet con sus esquemas
    # Priorizar esquemas CIP4 del catálogo sobre los dinámicos
    pps_to_scheme = {}
    for scheme in validated_schemes:
        pps = scheme['pages_per_sheet']
        if pps not in pps_to_scheme:
            pps_to_scheme[pps] = scheme
        else:
            existing = pps_to_scheme[pps]
            existing_is_cip4 = existing['id'].startswith('CIP4_')
            new_is_cip4 = scheme['id'].startswith('CIP4_')
            # CIP4 siempre gana sobre dinámico
            if new_is_cip4 and not existing_is_cip4:
                pps_to_scheme[pps] = scheme
            elif not new_is_cip4 and existing_is_cip4:
                pass  # Mantener CIP4
            elif scheme.get('aprovechamiento', 0) > existing.get('aprovechamiento', 0):
                pps_to_scheme[pps] = scheme

    denominations = sorted(pps_to_scheme.keys())

    if not denominations:
        return {'selected_scheme_ids': [], 'scheme_counts': {}, 'method': 'dp'}

    # Permitimos un margen de exceso para encontrar la solución
    max_target = num_paginas + max(denominations)

    # dp[i] = (min_sheets, waste, prev_state)
    # min_sheets = mínimo número de pliegos para cubrir exactamente i páginas
    # waste = páginas vacías
    INF = float('inf')

    # dp[i] almacena el mínimo número de pliegos para cubrir al menos i páginas
    # Buscamos el mínimo en dp[num_paginas .. max_target]
    dp = [INF] * (max_target + 1)
    dp_parent = [None] * (max_target + 1)  # Para reconstruir la solución
    dp[0] = 0

    for target in range(1, max_target + 1):
        for denom in denominations:
            prev = target - denom
            if prev >= 0 and dp[prev] < INF:
                if dp[prev] + 1 < dp[target]:
                    dp[target] = dp[prev] + 1
                    dp_parent[target] = (prev, denom)

    # Encontrar el target óptimo: el que tiene num_paginas <= target y mínimo
    # (desperdicio, número de pliegos)
    best_target = None
    best_score = (INF, INF)  # (waste, sheets)

    for target in range(num_paginas, max_target + 1):
        if dp[target] < INF:
            waste = target - num_paginas
            score = (waste, dp[target])
            if score < best_score:
                best_score = score
                best_target = target

    if best_target is None:
        log_info("⚠️ DP no encontró solución, fallback a greedy")
        return _select_greedy(validated_schemes, num_paginas)

    # Reconstruir la solución
    scheme_counts = {}
    selected_scheme_ids = []
    current = best_target

    while current > 0 and dp_parent[current] is not None:
        prev, denom = dp_parent[current]
        scheme = pps_to_scheme[denom]
        scheme_id = scheme['id']
        scheme_counts[scheme_id] = scheme_counts.get(scheme_id, 0) + 1
        selected_scheme_ids.append(scheme_id)
        current = prev

    log_info(f"🧮 DP: target={best_target}, waste={best_target - num_paginas}, sheets={len(selected_scheme_ids)}")

    return {
        'selected_scheme_ids': selected_scheme_ids,
        'scheme_counts': scheme_counts,
        'method': 'dynamic_programming'
    }


# =============================================================================
# MOTOR PRINCIPAL
# =============================================================================

def calculate_schemes(
    num_paginas: int,
    copies: int,
    ancho_pagina: float,
    alto_pagina: float,
    ancho_pliego: float,
    alto_pliego: float,
    front_colors: int = 4,
    back_colors: int = 4,
    machine_type: Optional[str] = None,
    binding_type: str = "gathering",
    print_units: Optional[int] = None,
    optimize: bool = True
) -> Dict[str, Any]:
    """
    Calcula la mejor combinación de esquemas para cubrir todas las páginas.

    Args:
        optimize: True = usar DP (óptimo), False = usar greedy (rápido)
    """
    log_info(f"🤖 Calculando esquemas para {num_paginas} páginas (optimize={optimize})")

    validated_schemes = get_validated_schemes(
        ancho_pliego=ancho_pliego,
        alto_pliego=alto_pliego,
        ancho_pagina=ancho_pagina,
        alto_pagina=alto_pagina,
        machine_type=machine_type
    )

    single_sided = (front_colors == 0) or (back_colors == 0)

    if single_sided:
        validated_schemes = [s for s in validated_schemes if s.get('work_style') == 'FlatWork']
    else:
        if print_units and print_units >= 8:
            log_info(f"⚡ Máquina de {print_units} cuerpos: filtrando solo Perfecting")
            validated_schemes = [s for s in validated_schemes if s.get('work_style') == 'Perfecting']
        else:
            log_info(f"⚡ Máquina de {print_units if print_units else '<8'} cuerpos: excluyendo Perfecting y FlatWork")
            validated_schemes = [
                s for s in validated_schemes
                if s.get('work_style') not in ('FlatWork', 'Perfecting')
            ]

    if not validated_schemes:
        if single_sided:
            raise ValueError("No hay esquemas 'FlatWork' compatibles.")
        if print_units and print_units >= 8:
            raise ValueError(
                f"La máquina de {print_units} cuerpos requiere esquemas 'Perfecting'. "
                "No se encontraron compatibles."
            )
        raise ValueError("No hay esquemas compatibles para las dimensiones dadas.")

    # Ordenar por pages_per_sheet descendente, priorizar CIP4, luego aprovechamiento
    is_landscape = ancho_pagina > alto_pagina

    def _sort_key(scheme):
        pps = scheme["pages_per_sheet"]
        is_cip4 = 0 if scheme.get("id", "").startswith("CIP4_") else 1
        util = scheme.get("aprovechamiento", 0)
        return (-pps, is_cip4, -util, scheme.get("name", ""))

    validated_schemes.sort(key=_sort_key)

    log_info(f"✅ {len(validated_schemes)} esquemas válidos")

    # Seleccionar esquemas
    if optimize:
        selection = _select_dynamic_programming(validated_schemes, num_paginas)
    else:
        selection = _select_greedy(validated_schemes, num_paginas)

    scheme_counts = selection['scheme_counts']
    selected_scheme_ids = selection['selected_scheme_ids']
    method = selection['method']

    # Construir respuesta detallada
    selected_schemes = []
    for scheme_id, count in scheme_counts.items():
        scheme = next((s for s in validated_schemes if s['id'] == scheme_id), None)
        if scheme:
            selected_schemes.append({
                'scheme_id': scheme['id'],
                'name': scheme['name'],
                'xmf': scheme.get('xmf') or scheme['name'],
                'rows': scheme['rows'],
                'cols': scheme['cols'],
                'pages_per_sheet': scheme['pages_per_sheet'],
                'work_style': scheme.get('work_style', 'SheetWork'),
                'layout_rotated': scheme.get('layout_rotated', False),
                'count': count,
                'aprovechamiento': scheme.get('aprovechamiento', 0),
                'page_layout': scheme.get('page_layout'),
                'page_rotations': scheme.get('page_rotations'),
                'config': scheme.get('config', {}),
                'copies_h': scheme.get('copies_h', 1),
                'copies_v': scheme.get('copies_v', 1),
                'copies_on_sheet': scheme.get('copies_on_sheet', 1),
            })

    total_schemes = sum(s['count'] for s in selected_schemes)
    total_pages = sum(s['pages_per_sheet'] * s['count'] for s in selected_schemes)
    empty_pages = max(0, total_pages - num_paginas)

    log_info(f"📊 Método: {method}, Pliegos: {total_schemes}, Páginas: {total_pages}, Vacías: {empty_pages}")

    return {
        'selected_schemes': selected_schemes,
        'total_schemes': total_schemes,
        'total_pages': total_pages,
        'empty_pages': empty_pages,
        'validated_schemes_count': len(validated_schemes),
        'selected_scheme_ids': selected_scheme_ids,
        'scheme_counts': scheme_counts,
        'optimization_method': method,
        'waste_pages': empty_pages
    }


# =============================================================================
# CÁLCULO DE COSTES Y TIEMPOS
# =============================================================================

def calculate_costs_from_schemes(
    schemes: List[Dict[str, Any]],
    copies: int,
    num_paginas: int,
    ancho_pagina: float,
    alto_pagina: float,
    ancho_pliego: float,
    alto_pliego: float,
    front_colors: int,
    back_colors: int,
    machine: Optional[Dict[str, Any]] = None,
    paper: Optional[Dict[str, Any]] = None,
    custom_setup_time: Optional[int] = None,
    custom_sheets_per_hour: Optional[int] = None,
    custom_maculatura: Optional[int] = None,
    custom_hourly_cost: Optional[float] = None,
    scheme_data_cache: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Calcula costes y tiempos a partir de esquemas seleccionados."""

    # Parámetros de máquina
    if machine:
        hourly_cost = custom_hourly_cost if custom_hourly_cost is not None else machine.get("hourly_cost", 0)
        cfa_percentage = machine.get("cfa_percentage", 0)
        setup_time = custom_setup_time if custom_setup_time is not None else machine.get("setup_time", 0)
        sheets_per_hour = custom_sheets_per_hour if custom_sheets_per_hour is not None else machine.get("sheets_per_hour", 0)
        maculatura_por_arranque = custom_maculatura if custom_maculatura is not None else machine.get("maculatura", 0)
        print_units = machine.get("print_units", 4)
        use_advanced_maculatura = machine.get("maculatura_avanzada", False)
    else:
        hourly_cost = custom_hourly_cost or 80.0
        cfa_percentage = 0
        setup_time = custom_setup_time or 15
        sheets_per_hour = custom_sheets_per_hour or 10000
        maculatura_por_arranque = custom_maculatura or 100
        print_units = 4
        use_advanced_maculatura = False

    # Procesar cada esquema
    schemes_used = []
    total_sheets = 0
    total_physical_sheets = 0
    total_plates = 0
    total_pages = 0
    is_any_workandturn = False

    for scheme_ref in schemes:
        sid = scheme_ref['scheme_id']
        scheme_data = get_scheme(sid)
        # Fallback: buscar en el cache de esquemas dinámicos
        if not scheme_data and scheme_data_cache:
            scheme_data = scheme_data_cache.get(sid)
        if not scheme_data:
            log_error(f"Esquema '{sid}' no encontrado en DB ni en cache")
            continue

        scheme_name = scheme_data.get("name", sid)
        rows = scheme_data.get("rows", 1)
        cols = scheme_data.get("cols", 1)
        pages_per_sheet = scheme_data.get("pages_per_sheet", rows * cols * 2)
        config = scheme_data.get("config", {})
        work_style = config.get("work_style", "SheetWork") if config else "SheetWork"

        # Lógica de work_style según cuerpos de máquina
        if print_units >= 8:
            if back_colors > 0:
                work_style = "Perfecting" if (front_colors + back_colors <= print_units) else "SheetWork"
            else:
                work_style = "SheetWork"
        elif work_style == "Perfecting":
            work_style = "SheetWork"

        es_tira_retira = work_style == "WorkAndTurn"
        if es_tira_retira:
            is_any_workandturn = True

        page_layout = scheme_data.get("page_layout")
        page_rotations = scheme_data.get("page_rotations")
        layout_rotated = scheme_data.get("layout_rotated", False)

        num_sheets = scheme_ref.get('count', 1)
        scheme_total_pages = pages_per_sheet * num_sheets

        # Pliegos físicos (con step-up: copias del esquema en el mismo pliego)
        copies_on_sheet = scheme_data.get('copies_on_sheet', 1)
        ejemplares_por_pliego = copies_on_sheet * (2 if es_tira_retira else 1)
        physical_sheets = math.ceil((num_sheets * copies) / ejemplares_por_pliego)

        # Planchas
        if es_tira_retira:
            plates_needed = front_colors * num_sheets
        else:
            plates_needed = (front_colors + back_colors) * num_sheets

        scheme_needs_two_passes = (back_colors > 0) and (front_colors + back_colors > print_units)

        total_sheets += num_sheets
        total_physical_sheets += physical_sheets
        total_plates += plates_needed
        total_pages += scheme_total_pages

        schemes_used.append({
            'scheme_id': scheme_ref['scheme_id'],
            'scheme_name': scheme_name,
            'rows': rows,
            'cols': cols,
            'pages_per_sheet': pages_per_sheet,
            'num_sheets': num_sheets,
            'total_pages': scheme_total_pages,
            'work_style': work_style,
            'es_tira_retira': es_tira_retira,
            'plates_needed': plates_needed,
            'needs_two_passes': scheme_needs_two_passes,
            'page_layout': page_layout,
            'page_rotations': page_rotations,
            'layout_rotated': layout_rotated,
            'config': config
        })

    # Maculatura
    if use_advanced_maculatura and machine:
        maculatura_base = machine.get("maculatura_base_minima", 5)
        maculatura_coef_planchas = machine.get("maculatura_coef_planchas", 40)
        maculatura_coef_millar = machine.get("maculatura_coef_millar", 5)
        millares = math.ceil(total_physical_sheets / 1000) if total_physical_sheets > 0 else 0
        total_maculatura = maculatura_base + (maculatura_coef_planchas * total_plates) + (maculatura_coef_millar * millares)
    else:
        total_maculatura = total_sheets * maculatura_por_arranque

    total_paper = total_physical_sheets + total_maculatura

    # Tiempos
    needs_two_passes = (back_colors > 0) and (front_colors + back_colors > print_units)
    effective_physical_sheets = total_physical_sheets * (2 if needs_two_passes else 1)
    total_sheets_to_print = effective_physical_sheets + total_maculatura

    if sheets_per_hour > 0:
        pure_printing_time_hours = total_sheets_to_print / sheets_per_hour
    else:
        pure_printing_time_hours = 0

    pure_printing_time_minutes = pure_printing_time_hours * 60

    if total_plates > 0 and print_units > 0:
        plate_changes = math.ceil(total_plates / print_units)
        plate_change_time = setup_time * 0.5 * plate_changes
    else:
        plate_changes = 0
        plate_change_time = 0

    total_time_minutes = setup_time + plate_change_time + pure_printing_time_minutes
    total_time_hours = total_time_minutes / 60

    # Costes
    cfa_cost = (hourly_cost * cfa_percentage / 100) if cfa_percentage > 0 else 0
    printing_cost = hourly_cost * total_time_hours

    paper_cost = None
    paper_name = None
    paper_cost_per_1000 = None
    paper_weight_kg = None
    maculatura_cost = None

    if paper:
        paper_name = paper.get("name", "")
        paper_cost_per_1000 = paper.get("price_per_1000", 0)
        paper_cost_per_sheet = paper_cost_per_1000 / 1000
        paper_cost = paper_cost_per_sheet * total_paper
        maculatura_cost = paper_cost_per_sheet * total_maculatura

        grammage = paper.get("grammage", 0)
        if grammage:
            sheet_area_m2 = (ancho_pliego / 1000) * (alto_pliego / 1000)
            sheet_weight_kg = (grammage * sheet_area_m2) / 1000
            paper_weight_kg = round(sheet_weight_kg * total_physical_sheets, 2)

    total_cost = cfa_cost + printing_cost
    if paper_cost is not None:
        total_cost += paper_cost

    return {
        'machine_id': machine.get('id') if machine else None,
        'machine_name': machine.get('name', '') if machine else None,
        'machine_type': machine.get('type', 'Offset') if machine else 'Offset',
        'copies': copies,
        'schemes_used': schemes_used,
        'total_sheets': total_sheets,
        'total_physical_sheets': total_physical_sheets,
        'total_plates': total_plates,
        'total_maculatura': total_maculatura,
        'total_paper': total_paper,
        'paper_id': paper.get('id') if paper else None,
        'paper_name': paper_name,
        'paper_cost_per_1000': paper_cost_per_1000,
        'paper_weight_kg': paper_weight_kg,
        'setup_time_minutes': float(setup_time),
        'printing_time_minutes': round(pure_printing_time_minutes, 2),
        'total_time_minutes': round(total_time_minutes, 2),
        'total_time_hours': round(total_time_hours, 4),
        'cfa_cost': round(cfa_cost, 2),
        'printing_cost': round(printing_cost, 2),
        'paper_cost': round(paper_cost, 2) if paper_cost is not None else None,
        'maculatura_cost': round(maculatura_cost, 2) if maculatura_cost is not None else None,
        'total_cost': round(total_cost, 2),
        'colors_front': front_colors,
        'colors_back': back_colors,
        'hourly_cost': hourly_cost,
        'sheets_per_hour': sheets_per_hour,
        'num_paginas': num_paginas,
        'is_workandturn': is_any_workandturn,
        'plate_changes': plate_changes,
        'pure_printing_time_minutes': round(pure_printing_time_minutes, 2),
        'esquemas_utilizados': [
            {
                'scheme_id': s['scheme_id'],
                'scheme_name': s['scheme_name'],
                'rows': s['rows'],
                'cols': s['cols'],
                'pages_per_sheet': s['pages_per_sheet'],
                'num_sheets': s['num_sheets'],
                'total_pages': s['total_pages'],
                'work_style': s['work_style']
            }
            for s in schemes_used
        ],
        'calculo_pliegos_info': {
            'version': 'impositor',
            'total_pages_covered': total_pages,
            'empty_pages': max(0, total_pages - num_paginas)
        }
    }
