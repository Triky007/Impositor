import React, { useState } from 'react';
import { Box, Typography, ToggleButton, ToggleButtonGroup } from '@mui/material';

/**
 * Componente para visualizar gráficamente un pliego con sus páginas.
 *
 * Muestra las zonas reservadas del pliego:
 * - BARRA DE COLOR (arriba): tira de control, 10mm
 * - PINZAS (abajo): zona de garra de la máquina, 10mm
 * - MÁRGENES LATERALES: espacio para marcas de corte/registro, 5mm cada lado
 *
 * Las páginas se posicionan SOLO dentro de la zona imprimible.
 */
const SheetPreview = ({
  anchoPliego,
  altoPliego,
  anchoPagina,
  altoPagina,
  paginasAncho,
  paginasAlto,
  sangrado = 3,
  pinzas = 10,
  barraColor = 10,
  margenLateral = 5,
  esTiraRetira = false,
  sheetType = 'Flat',
  pageLayout = null,
  esquemaNombre = '',
  medianil = 5,
  medianilV = null,
  medianilH = null,
  schemeConfig = null,
  pageRotations = null,
  layoutRotated = false,
  tipoPlegado = 'cabezaPie',
  copiesH = 1,
  copiesV = 1,
}) => {
  const [lado, setLado] = useState('cara');

  const sheetTypeActual = esTiraRetira ? 'WorkAndTurn' : sheetType;
  const isSingleSided = sheetTypeActual === 'Flat' || sheetTypeActual === 'FlatWork' ||
    (pageLayout && pageLayout.front && !pageLayout.back);

  // ============================================================
  // ESCALA
  // ============================================================
  const maxWidth = 500;
  const maxHeight = 400;
  const escalaAncho = maxWidth / anchoPliego;
  const escalaAlto = maxHeight / altoPliego;
  const escala = Math.min(escalaAncho, escalaAlto, 1);

  const anchoEscalado = anchoPliego * escala;
  const altoEscalado = altoPliego * escala;

  // Dimensiones reales en mm (intercambiar si layoutRotated para el grid)
  const gridAnchoPag = layoutRotated ? altoPagina : anchoPagina;
  const gridAltoPag = layoutRotated ? anchoPagina : altoPagina;
  const anchoPaginaConSangrado = gridAnchoPag + sangrado * 2;
  const altoPaginaConSangrado = gridAltoPag + sangrado * 2;

  // Zonas reservadas escaladas
  const pinzasEsc = pinzas * escala;
  const barraColorEsc = barraColor * escala;
  const margenLatEsc = margenLateral * escala;
  const sangradoEsc = sangrado * escala;

  // Zona imprimible escalada
  const anchoImprimible = anchoEscalado - margenLatEsc * 2;
  const altoImprimible = altoEscalado - pinzasEsc - barraColorEsc;

  // Página + sangrado escalado (dimensiones del grid, rotadas si aplica)
  const anchoPagSangEsc = anchoPaginaConSangrado * escala;
  const altoPagSangEsc = altoPaginaConSangrado * escala;
  const medianilEsc = medianil * escala;

  // ============================================================
  // COLORES
  // ============================================================
  const pageColors = ['#dbeafe', '#d1fae5', '#fef9c3', '#fce7f3', '#ede9fe', '#e0f2fe'];
  const getPageColor = (num) => pageColors[(num - 1) % pageColors.length];
  const getTextColor = (num) => {
    const colors = ['#1d4ed8', '#15803d', '#a16207', '#be185d', '#6d28d9', '#0369a1'];
    return colors[(num - 1) % colors.length];
  };

  // ============================================================
  // CÁLCULO DE POSICIONES
  // ============================================================
  const paginas = [];
  const medianiles = [];

  // Determinar layout actual (front o back)
  const showToggle = !isSingleSided && pageLayout?.back;

  const renderLayout = (layoutData, side, forcedStartX = null, forcedStartY = null) => {
    if (!layoutData) return;
    const numFilas = layoutData.length;
    const numCols = layoutData[0]?.length || 0;

    // Medianiles para este bloque
    const medV = medianilV || (numCols > 1 ? Array(numCols - 1).fill(medianil) : []);
    const medH = medianilH || (numFilas > 1 ? Array(numFilas - 1).fill(medianil) : []);
    const totalMedV = medV.reduce((s, v) => s + v, 0) * escala;
    const totalMedH = medH.reduce((s, v) => s + v, 0) * escala;

    // Tamaño total del bloque
    const anchoBloque = anchoPagSangEsc * numCols + totalMedV;
    const altoBloque = altoPagSangEsc * numFilas + totalMedH;

    // Usar posición forzada o centrar dentro de la zona imprimible
    const startX = forcedStartX !== null ? forcedStartX
      : margenLatEsc + (anchoImprimible - anchoBloque) / 2;
    const startY = forcedStartY !== null ? forcedStartY
      : barraColorEsc + (altoImprimible - altoBloque) / 2;

    // Posiciones X de cada columna
    const colPositions = [];
    let cx = startX;
    for (let c = 0; c < numCols; c++) {
      colPositions.push(cx);
      cx += anchoPagSangEsc;
      if (c < numCols - 1) {
        const medWidth = (medV[c] || medianil) * escala;
        medianiles.push({
          x: cx, y: startY,
          width: medWidth, height: altoBloque,
          label: `${medV[c] || medianil}mm`,
          orientation: 'vertical'
        });
        cx += medWidth;
      }
    }

    // Posiciones Y de cada fila
    const rowPositions = [];
    let ry = startY;
    for (let r = 0; r < numFilas; r++) {
      rowPositions.push(ry);
      ry += altoPagSangEsc;
      if (r < numFilas - 1) {
        const medHeight = (medH[r] || medianil) * escala;
        medianiles.push({
          x: startX, y: ry,
          width: anchoBloque, height: medHeight,
          label: `${medH[r] || medianil}mm`,
          orientation: 'horizontal'
        });
        ry += medHeight;
      }
    }

    // Posicionar páginas con rotación según tipoPlegado
    const layoutNumFilas = layoutData.length;

    layoutData.forEach((fila, fi) => {
      fila.forEach((numPagina, ci) => {
        let rotation = layoutRotated ? 90 : 0;

        if (layoutNumFilas > 1) {
          const isTopHalf = fi < Math.ceil(layoutNumFilas / 2);

          if (tipoPlegado === 'cabezaCabeza') {
            rotation = isTopHalf ? (rotation + 180) % 360 : rotation;
          } else if (tipoPlegado === 'piePie') {
            rotation = isTopHalf ? rotation : (rotation + 180) % 360;
          }
        }

        paginas.push({
          x: colPositions[ci],
          y: rowPositions[fi],
          num: numPagina,
          side,
          rotation,
        });
      });
    });
  };

  if (pageLayout) {
    const ladoKey = lado === 'cara' ? 'front' : 'back';
    const layoutCara = pageLayout[ladoKey] || pageLayout.front;
    const sideLabel = pageLayout[ladoKey] ? ladoKey : 'front';
    const nCopiesH = copiesH || 1;
    const nCopiesV = copiesV || 1;

    if (nCopiesH === 1 && nCopiesV === 1) {
      // Una sola copia: centrar como siempre
      renderLayout(layoutCara, sideLabel);
    } else {
      // Multi-copy (step-up): calcular ensemble y distribuir
      const numFilas = layoutCara.length;
      const numCols = layoutCara[0]?.length || 0;
      const medV = medianilV || (numCols > 1 ? Array(numCols - 1).fill(medianil) : []);
      const medH = medianilH || (numFilas > 1 ? Array(numFilas - 1).fill(medianil) : []);
      const totalMedV = medV.reduce((s, v) => s + v, 0) * escala;
      const totalMedH = medH.reduce((s, v) => s + v, 0) * escala;

      const blockWidth = anchoPagSangEsc * numCols + totalMedV;
      const blockHeight = altoPagSangEsc * numFilas + totalMedH;
      const calleEsc = 10 * escala; // 10mm de calle

      // Dimensiones totales del ensemble
      const totalWidth = blockWidth * nCopiesH + calleEsc * (nCopiesH - 1);
      const totalHeight = blockHeight * nCopiesV + calleEsc * (nCopiesV - 1);

      // Centrar ensemble en la zona imprimible
      const ensStartX = margenLatEsc + (anchoImprimible - totalWidth) / 2;
      const ensStartY = barraColorEsc + (altoImprimible - totalHeight) / 2;

      for (let cv = 0; cv < nCopiesV; cv++) {
        for (let ch = 0; ch < nCopiesH; ch++) {
          const copyX = ensStartX + ch * (blockWidth + calleEsc);
          const copyY = ensStartY + cv * (blockHeight + calleEsc);
          renderLayout(layoutCara, sideLabel, copyX, copyY);
        }
      }

      // Añadir calles (separadores entre copias) - verticales
      for (let ch = 0; ch < nCopiesH - 1; ch++) {
        const calleX = ensStartX + (ch + 1) * blockWidth + ch * calleEsc;
        medianiles.push({
          x: calleX, y: ensStartY,
          width: calleEsc, height: totalHeight,
          label: '10mm', orientation: 'vertical', isSeparator: true,
        });
      }
      // Calles horizontales
      for (let cv = 0; cv < nCopiesV - 1; cv++) {
        const calleY = ensStartY + (cv + 1) * blockHeight + cv * calleEsc;
        medianiles.push({
          x: ensStartX, y: calleY,
          width: totalWidth, height: calleEsc,
          label: '10mm', orientation: 'horizontal', isSeparator: true,
        });
      }
    }
  }

  // ============================================================
  // LÍNEAS DE PLEGADO Y LOMO
  // ============================================================
  const foldLines = [];
  const folds = schemeConfig?.folds || [];
  const spine = schemeConfig?.spine || null;

  if (folds.length > 0 && medianiles.length > 0 && paginas.length > 0) {
    const verticalMeds = medianiles.filter(m => m.orientation === 'vertical' && !m.isSeparator);
    const horizontalMeds = medianiles.filter(m => m.orientation === 'horizontal');

    const uniqueYs = [...new Set(paginas.map(p => p.y))].sort((a, b) => a - b);
    const uniqueXs = [...new Set(paginas.map(p => p.x))].sort((a, b) => a - b);

    folds.forEach(fold => {
      if (!fold.is_spine) return;

      const medsArr = fold.orientation === 'vertical' ? verticalMeds : horizontalMeds;
      const med = medsArr[fold.index];
      if (!med) return;

      if (fold.orientation === 'vertical') {
        uniqueYs.forEach(rowY => {
          foldLines.push({
            x: med.x + med.width / 2, y: rowY,
            length: altoPagSangEsc, orientation: 'vertical',
          });
        });
      } else {
        uniqueXs.forEach(colX => {
          foldLines.push({
            x: colX, y: med.y + med.height / 2,
            length: anchoPagSangEsc, orientation: 'horizontal',
          });
        });
      }
    });
  }

  // Auto-detectar lomos para esquemas dinámicos (sin fold metadata)
  // Las páginas se agrupan en dípticos: cada 2 filas (rotado) o 2 columnas (normal)
  // forman un díptico unido por el lomo. Medianiles pares (0,2,4...) = lomo.
  if (folds.length === 0 && !isSingleSided && medianiles.length > 0 && paginas.length > 0) {
    const uniqueYs = [...new Set(paginas.map(p => p.y))].sort((a, b) => a - b);
    const uniqueXs = [...new Set(paginas.map(p => p.x))].sort((a, b) => a - b);

    if (layoutRotated) {
      // Rotado: lomos en medianiles HORIZONTALES pares (entre filas 0-1, 2-3, 4-5...)
      const horizMeds = medianiles.filter(m => m.orientation === 'horizontal');
      horizMeds.forEach((med, idx) => {
        if (idx % 2 !== 0) return; // Solo pares son lomos
        uniqueXs.forEach(colX => {
          foldLines.push({
            x: colX, y: med.y + med.height / 2,
            length: anchoPagSangEsc, orientation: 'horizontal',
          });
        });
      });
    } else {
      // Normal: lomos en medianiles VERTICALES pares (entre cols 0-1, 2-3, 4-5...)
      const vertMeds = medianiles.filter(m => m.orientation === 'vertical' && !m.isSeparator);
      vertMeds.forEach((med, idx) => {
        if (idx % 2 !== 0) return; // Solo pares son lomos
        uniqueYs.forEach(rowY => {
          foldLines.push({
            x: med.x + med.width / 2, y: rowY,
            length: altoPagSangEsc, orientation: 'vertical',
          });
        });
      });
    }
  }

  if (!pageLayout) {
    // Fallback: grid sin layout
    const numCols = paginasAncho;
    const numFilas = paginasAlto;
    const totalMedV = Math.max(0, numCols - 1) * medianilEsc;
    const totalMedH = Math.max(0, numFilas - 1) * medianilEsc;
    const anchoBloque = anchoPagSangEsc * numCols + totalMedV;
    const altoBloque = altoPagSangEsc * numFilas + totalMedH;
    const startX = margenLatEsc + (anchoImprimible - anchoBloque) / 2;
    const startY = barraColorEsc + (altoImprimible - altoBloque) / 2;

    for (let fila = 0; fila < numFilas; fila++) {
      for (let col = 0; col < numCols; col++) {
        const x = startX + col * (anchoPagSangEsc + medianilEsc);
        const y = startY + fila * (altoPagSangEsc + medianilEsc);
        paginas.push({ x, y, num: fila * numCols + col + 1, side: 'front' });
      }
    }
  }

  // ============================================================
  // APROVECHAMIENTO (solo una cara, max 100%)
  // ============================================================
  const areaPliegos = anchoPliego * altoPliego;
  const areaPaginas = anchoPagina * altoPagina * paginasAncho * paginasAlto;
  const aprovechamiento = areaPliegos > 0 ? Math.min(100, (areaPaginas / areaPliegos) * 100) : 0;

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 1.5 }}>
      {/* Toggle front/back */}
      {showToggle && (
        <ToggleButtonGroup
          value={lado} exclusive size="small"
          onChange={(_, v) => { if (v) setLado(v); }}
          sx={{ '& .MuiToggleButton-root': { px: 2, py: 0.3, fontSize: 12 } }}
        >
          <ToggleButton value="cara">Anverso</ToggleButton>
          <ToggleButton value="dorso">Reverso</ToggleButton>
        </ToggleButtonGroup>
      )}

      {/* Sheet */}
      <Box sx={{
        position: 'relative',
        width: anchoEscalado,
        height: altoEscalado,
        border: '2px solid #374151',
        borderRadius: 1,
        bgcolor: '#ffffff',
        overflow: 'hidden',
      }}>

        {/* ===== BARRA DE COLOR (arriba) ===== */}
        <Box sx={{
          position: 'absolute', top: 0, left: 0, right: 0,
          height: barraColorEsc,
          bgcolor: 'rgba(59, 130, 246, 0.06)',
          borderBottom: '1.5px dashed rgba(59, 130, 246, 0.35)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          {barraColorEsc > 8 && (
            <Typography sx={{ fontSize: 7, color: '#3b82f6', opacity: 0.7, letterSpacing: 0.5 }}>
              BARRA DE COLOR
            </Typography>
          )}
        </Box>

        {/* ===== PINZAS / GARRA (abajo) ===== */}
        <Box sx={{
          position: 'absolute', bottom: 0, left: 0, right: 0,
          height: pinzasEsc,
          bgcolor: 'rgba(239, 68, 68, 0.08)',
          borderTop: '1.5px dashed rgba(239, 68, 68, 0.4)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          {pinzasEsc > 8 && (
            <Typography sx={{ fontSize: 7, color: '#ef4444', opacity: 0.7, letterSpacing: 0.5 }}>
              PINZAS {pinzas}mm
            </Typography>
          )}
        </Box>

        {/* ===== MÁRGENES LATERALES ===== */}
        {/* Izquierdo */}
        <Box sx={{
          position: 'absolute', top: barraColorEsc, left: 0,
          width: margenLatEsc,
          height: altoImprimible,
          bgcolor: 'rgba(156, 163, 175, 0.06)',
          borderRight: '1px dotted rgba(156, 163, 175, 0.3)',
        }} />
        {/* Derecho */}
        <Box sx={{
          position: 'absolute', top: barraColorEsc, right: 0,
          width: margenLatEsc,
          height: altoImprimible,
          bgcolor: 'rgba(156, 163, 175, 0.06)',
          borderLeft: '1px dotted rgba(156, 163, 175, 0.3)',
        }} />

        {/* ===== MEDIANILES ===== */}
        {medianiles.map((m, i) => (
          <Box key={`med-${i}`} sx={{
            position: 'absolute',
            left: m.x, top: m.y,
            width: m.width, height: m.height,
            bgcolor: m.isSeparator
              ? 'rgba(239, 68, 68, 0.08)'
              : 'rgba(99, 102, 241, 0.06)',
            borderLeft: m.orientation === 'vertical'
              ? `1px dashed ${m.isSeparator ? 'rgba(239, 68, 68, 0.4)' : 'rgba(99, 102, 241, 0.25)'}`
              : 'none',
            borderRight: m.orientation === 'vertical'
              ? `1px dashed ${m.isSeparator ? 'rgba(239, 68, 68, 0.4)' : 'rgba(99, 102, 241, 0.25)'}`
              : 'none',
            borderTop: m.orientation === 'horizontal'
              ? '1px dashed rgba(99, 102, 241, 0.25)'
              : 'none',
            borderBottom: m.orientation === 'horizontal'
              ? '1px dashed rgba(99, 102, 241, 0.25)'
              : 'none',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            zIndex: 1,
          }}>
            {m.label && m.width > 6 && (
              <Typography sx={{
                fontSize: 7, color: m.isSeparator ? '#ef4444' : '#6366f1',
                writingMode: m.orientation === 'vertical' ? 'vertical-rl' : 'horizontal-tb',
                textOrientation: 'mixed', opacity: 0.8, fontWeight: m.isSeparator ? 700 : 400,
              }}>
                {m.label}
              </Typography>
            )}
          </Box>
        ))}

        {/* ===== PÁGINAS ===== */}
        {paginas.map((pag, i) => (
          <Box key={i} sx={{
            position: 'absolute',
            left: pag.x,
            top: pag.y,
            width: anchoPagSangEsc,
            height: altoPagSangEsc,
            bgcolor: getPageColor(pag.num),
            border: `${Math.max(1, sangradoEsc * 0.8)}px solid rgba(245, 158, 11, 0.35)`,
            boxSizing: 'border-box',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            transition: 'all 0.15s',
            zIndex: 2,
            '&:hover': {
              transform: 'scale(1.04)',
              zIndex: 10,
              boxShadow: '0 2px 12px rgba(0,0,0,0.18)',
            },
          }}>
            {/* Número de página — orientado hacia la cabeza */}
            <Typography sx={{
              fontSize: Math.max(10, Math.min(20, anchoPagSangEsc / 3)),
              fontWeight: 700,
              color: getTextColor(pag.num),
              userSelect: 'none',
              transform: pag.rotation ? `rotate(${pag.rotation}deg)` : 'none',
            }}>
              {pag.num}
            </Typography>
            {/* Indicador de cabeza (HEAD) — línea azul en el borde */}
            {pag.rotation != null && (
              <Box sx={{
                position: 'absolute',
                ...(pag.rotation === 0
                  ? { top: 0, left: 0, width: '100%', height: 6 }
                  : pag.rotation === 180
                  ? { bottom: 0, left: 0, width: '100%', height: 6 }
                  : pag.rotation === 90
                  ? { top: 0, right: 0, width: 6, height: '100%' }
                  : { top: 0, left: 0, width: 6, height: '100%' }),
                bgcolor: '#2563eb',
                opacity: 0.85,
                pointerEvents: 'none',
                zIndex: 3,
                borderRadius: pag.rotation === 0 ? '2px 2px 0 0'
                  : pag.rotation === 180 ? '0 0 2px 2px'
                  : pag.rotation === 90 ? '0 2px 2px 0'
                  : '2px 0 0 2px',
              }} />
            )}
          </Box>
        ))}

        {/* ===== LÍNEAS DE LOMO (rojo) ===== */}
        {foldLines.map((fold, i) => {
          const isVertical = fold.orientation === 'vertical';
          const dir = isVertical ? 'bottom' : 'right';
          return (
            <Box key={`lomo-${i}`} sx={{
              position: 'absolute',
              left: isVertical ? fold.x - 1.5 : fold.x,
              top: isVertical ? fold.y : fold.y - 1.5,
              width: isVertical ? 3 : fold.length,
              height: isVertical ? fold.length : 3,
              background: `repeating-linear-gradient(to ${dir}, #dc2626 0px, #dc2626 5px, transparent 5px, transparent 8px)`,
              zIndex: 12,
              pointerEvents: 'none',
            }}>
              <Typography sx={{
                position: 'absolute',
                ...(isVertical ? {
                  top: '50%', left: '50%',
                  transform: 'translate(-50%, -50%) rotate(-90deg)',
                } : {
                  top: '50%', left: '50%',
                  transform: 'translate(-50%, -50%)',
                }),
                fontSize: 8, fontWeight: 800, color: '#dc2626',
                bgcolor: 'rgba(255,255,255,0.92)',
                px: 0.6, py: 0.1, borderRadius: 0.5,
                whiteSpace: 'nowrap', letterSpacing: 1.5,
                border: '1px solid rgba(220,38,38,0.4)',
                boxShadow: '0 0 4px rgba(220,38,38,0.15)',
              }}>
                LOMO
              </Typography>
            </Box>
          );
        })}
        {!isSingleSided && pageLayout?.back && (
          <Typography sx={{
            position: 'absolute', top: barraColorEsc + 3, right: 6,
            fontSize: 8, fontWeight: 600,
            color: lado === 'cara' ? '#1976d2' : '#d32f2f',
            bgcolor: lado === 'cara' ? 'rgba(25,118,210,0.08)' : 'rgba(211,47,47,0.08)',
            px: 0.8, py: 0.1, borderRadius: 0.5, zIndex: 5,
          }}>
            {lado === 'cara' ? 'ANVERSO' : 'REVERSO'}
          </Typography>
        )}
      </Box>

      {/* Info bar */}
      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', justifyContent: 'center' }}>
        <Typography sx={{ fontSize: 11, color: '#64748b' }}>
          Pliego: {anchoPliego}×{altoPliego}mm
        </Typography>
        <Typography sx={{ fontSize: 11, color: '#64748b' }}>
          Página: {anchoPagina}×{altoPagina}mm{layoutRotated ? ' (Rotado 90°)' : ''}
        </Typography>
        <Typography sx={{
          fontSize: 11, fontWeight: 700,
          color: aprovechamiento > 70 ? '#10b981' : aprovechamiento > 50 ? '#f59e0b' : '#ef4444',
        }}>
          Aprovechamiento: {aprovechamiento.toFixed(1)}%
        </Typography>
      </Box>
    </Box>
  );
};

export default SheetPreview;
