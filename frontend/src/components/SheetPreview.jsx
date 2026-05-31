import React, { useState } from 'react';
import { Box, Typography, ToggleButton, ToggleButtonGroup } from '@mui/material';

/**
 * Componente para visualizar gráficamente un pliego con sus páginas.
 * Portado desde Imprenta — versión simplificada para Impositor.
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
  margenLateral = 5,
  margenSuperior = 5,
  margenInferior = 5,
  esTiraRetira = false,
  sheetType = 'Flat',
  pageLayout = null,
  esquemaNombre = '',
  medianil = 5,
  orientacion = 'Rotate0',
}) => {
  const [lado, setLado] = useState('cara');

  const sheetTypeActual = esTiraRetira ? 'WorkAndTurn' : sheetType;
  const isSingleSided = sheetTypeActual === 'Flat' || sheetTypeActual === 'FlatWork' ||
    (pageLayout && pageLayout.front && !pageLayout.back);

  // Scaling
  const maxWidth = 460;
  const maxHeight = 360;
  const escalaAncho = maxWidth / anchoPliego;
  const escalaAlto = maxHeight / altoPliego;
  const escala = Math.min(escalaAncho, escalaAlto, 1);

  const anchoEscalado = anchoPliego * escala;
  const altoEscalado = altoPliego * escala;
  const anchoPaginaEscalado = anchoPagina * escala;
  const altoPaginaEscalado = altoPagina * escala;
  const sangradoEscalado = sangrado * escala;
  const pinzasEscalado = pinzas * escala;
  const medianilEscalado = medianil * escala;

  // Colors
  const pageColors = ['#dbeafe', '#d1fae5', '#fef9c3', '#fce7f3', '#ede9fe', '#e0f2fe'];
  const getPageColor = (num) => pageColors[(num - 1) % pageColors.length];
  const getTextColor = (num) => num <= 4 ? '#16a34a' : '#9f1239';

  const paginas = [];
  const medianiles = [];

  // WorkAndTurn: show front and back side by side
  if ((esTiraRetira || sheetType === 'WorkAndTurn') && pageLayout) {
    const frontCols = pageLayout.front ? pageLayout.front[0]?.length || 0 : 0;
    const backCols = pageLayout.back ? pageLayout.back[0]?.length || 0 : 0;
    const numFilas = pageLayout.front ? pageLayout.front.length : 0;

    const anchoFront = anchoPaginaEscalado * frontCols;
    const anchoBack = anchoPaginaEscalado * backCols;
    const anchoTotal = anchoFront + medianilEscalado + anchoBack;
    const separacionFilas = 5 * escala;
    const altoTotal = (altoPaginaEscalado * numFilas) + (separacionFilas * Math.max(0, numFilas - 1));

    const startX = (anchoEscalado - anchoTotal) / 2;
    const startY = (altoEscalado - pinzasEscalado - altoTotal) / 2;

    // Front pages
    if (pageLayout.front) {
      pageLayout.front.forEach((fila, fi) => {
        fila.forEach((numPagina, ci) => {
          const x = startX + ci * anchoPaginaEscalado;
          const y = startY + fi * (altoPaginaEscalado + separacionFilas);
          paginas.push({ x, y, num: numPagina, side: 'front' });
        });
      });
    }

    // Medianil central
    if (pageLayout.front && pageLayout.back && medianil > 0) {
      medianiles.push({
        x: startX + anchoFront,
        y: startY,
        width: medianilEscalado,
        height: altoTotal,
      });
    }

    // Back pages
    if (pageLayout.back) {
      const offsetX = anchoFront + medianilEscalado;
      pageLayout.back.forEach((fila, fi) => {
        fila.forEach((numPagina, ci) => {
          const x = startX + offsetX + ci * anchoPaginaEscalado;
          const y = startY + fi * (altoPaginaEscalado + separacionFilas);
          paginas.push({ x, y, num: numPagina, side: 'back' });
        });
      });
    }
  } else if (pageLayout) {
    // Normal: show front or back based on toggle
    const ladoKey = lado === 'cara' ? 'front' : 'back';
    const layoutCara = pageLayout[ladoKey];

    if (layoutCara) {
      const numCols = layoutCara[0]?.length || 0;
      const numFilas = layoutCara.length;
      const separacionFilas = 5 * escala;

      const anchoTotal = anchoPaginaEscalado * numCols;
      const altoTotal = (altoPaginaEscalado * numFilas) + (separacionFilas * Math.max(0, numFilas - 1));

      const startX = (anchoEscalado - anchoTotal) / 2;
      const startY = (altoEscalado - pinzasEscalado - altoTotal) / 2;

      layoutCara.forEach((fila, fi) => {
        fila.forEach((numPagina, ci) => {
          const x = startX + ci * anchoPaginaEscalado;
          const y = startY + fi * (altoPaginaEscalado + separacionFilas);
          paginas.push({ x, y, num: numPagina, side: ladoKey });
        });
      });
    }
  } else {
    // Fallback: grid without layout
    const espH = (anchoEscalado - 2 * margenLateral * escala - paginasAncho * anchoPaginaEscalado) / (paginasAncho + 1);
    const espV = (altoEscalado - (margenSuperior + margenInferior) * escala - pinzasEscalado - paginasAlto * altoPaginaEscalado) / (paginasAlto + 1);

    for (let fila = 0; fila < paginasAlto; fila++) {
      for (let col = 0; col < paginasAncho; col++) {
        const x = margenLateral * escala + espH + col * (anchoPaginaEscalado + espH);
        const y = margenSuperior * escala + pinzasEscalado + espV + fila * (altoPaginaEscalado + espV);
        paginas.push({ x, y, num: fila * paginasAncho + col + 1, side: 'front' });
      }
    }
  }

  const showToggle = !isSingleSided && !(esTiraRetira || sheetType === 'WorkAndTurn') && pageLayout?.back;

  // Waste calculation
  const areaPliegos = anchoPliego * altoPliego;
  const areaPaginas = anchoPagina * altoPagina * paginasAncho * paginasAlto;
  const mult = (esTiraRetira || sheetType === 'WorkAndTurn') ? 2 : 1;
  const aprovechamiento = areaPliegos > 0 ? Math.min(100, (areaPaginas * mult / areaPliegos) * 100) : 0;

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 1.5 }}>
      {/* Toggle front/back */}
      {showToggle && (
        <ToggleButtonGroup
          value={lado} exclusive size="small"
          onChange={(_, v) => { if (v) setLado(v); }}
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
        {/* Gripper zone */}
        <Box sx={{
          position: 'absolute', bottom: 0, left: 0, right: 0,
          height: pinzasEscalado,
          bgcolor: 'rgba(239, 68, 68, 0.08)',
          borderTop: '1px dashed rgba(239, 68, 68, 0.3)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <Typography sx={{ fontSize: 8, color: '#ef4444', opacity: 0.6 }}>
            PINZAS {pinzas}mm
          </Typography>
        </Box>

        {/* Medianiles */}
        {medianiles.map((m, i) => (
          <Box key={`medianil-${i}`} sx={{
            position: 'absolute', left: m.x, top: m.y,
            width: m.width, height: m.height,
            bgcolor: 'rgba(99, 102, 241, 0.06)',
            borderLeft: '1px dashed rgba(99, 102, 241, 0.25)',
            borderRight: '1px dashed rgba(99, 102, 241, 0.25)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>
            <Typography sx={{
              fontSize: 7, color: '#6366f1', writingMode: 'vertical-rl',
              textOrientation: 'mixed', opacity: 0.7,
            }}>
              {medianil}mm
            </Typography>
          </Box>
        ))}

        {/* Pages */}
        {paginas.map((pag, i) => (
          <Box key={i} sx={{
            position: 'absolute',
            left: pag.x - sangradoEscalado,
            top: pag.y - sangradoEscalado,
            width: anchoPaginaEscalado + sangradoEscalado * 2,
            height: altoPaginaEscalado + sangradoEscalado * 2,
            bgcolor: getPageColor(pag.num),
            border: `${Math.max(1, sangradoEscalado)}px solid rgba(245, 158, 11, 0.4)`,
            boxSizing: 'border-box',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            transition: 'all 0.2s',
            '&:hover': { transform: 'scale(1.03)', zIndex: 10, boxShadow: '0 2px 8px rgba(0,0,0,0.15)' },
          }}>
            <Typography sx={{
              fontSize: Math.max(10, Math.min(18, anchoPaginaEscalado / 3)),
              fontWeight: 700,
              color: getTextColor(pag.num),
            }}>
              {pag.num}
            </Typography>
          </Box>
        ))}

        {/* Labels */}
        {(esTiraRetira || sheetType === 'WorkAndTurn') && pageLayout && (
          <>
            <Typography sx={{
              position: 'absolute', top: 4, left: '25%', transform: 'translateX(-50%)',
              fontSize: 9, fontWeight: 700, color: '#1976d2', bgcolor: 'rgba(25,118,210,0.08)',
              px: 1, borderRadius: 1,
            }}>FRONT</Typography>
            <Typography sx={{
              position: 'absolute', top: 4, right: '25%', transform: 'translateX(50%)',
              fontSize: 9, fontWeight: 700, color: '#d32f2f', bgcolor: 'rgba(211,47,47,0.08)',
              px: 1, borderRadius: 1,
            }}>BACK</Typography>
          </>
        )}
      </Box>

      {/* Info bar */}
      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', justifyContent: 'center' }}>
        <Typography sx={{ fontSize: 11, color: '#64748b' }}>
          📏 Pliego: {anchoPliego}×{altoPliego}mm
        </Typography>
        <Typography sx={{ fontSize: 11, color: '#64748b' }}>
          📄 Página: {anchoPagina}×{altoPagina}mm
        </Typography>
        <Typography sx={{
          fontSize: 11, fontWeight: 700,
          color: aprovechamiento > 70 ? '#10b981' : aprovechamiento > 50 ? '#f59e0b' : '#ef4444',
        }}>
          📊 Aprovechamiento: {aprovechamiento.toFixed(1)}%
        </Typography>
      </Box>
    </Box>
  );
};

export default SheetPreview;
