import React, { useState, useEffect } from 'react';
import {
  Box, Grid, Card, CardContent, Typography, Chip, Button, IconButton,
  Dialog, DialogTitle, DialogContent, DialogActions, TextField,
  CircularProgress, Alert, FormControl, InputLabel, Select, MenuItem,
  Tooltip
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import VisibilityIcon from '@mui/icons-material/Visibility';
import ViewQuiltIcon from '@mui/icons-material/ViewQuilt';
import SchemeService from '../services/schemeService';
import SheetPreview from './SheetPreview';
import useShowComponentNames from '../hooks/useShowComponentNames';

const SchemesCatalog = () => {
  const showComponentNames = useShowComponentNames();
  const [schemes, setSchemes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [previewScheme, setPreviewScheme] = useState(null);
  const [showPreview, setShowPreview] = useState(false);

  const load = async () => {
    try {
      setLoading(true);
      const data = await SchemeService.getAll();
      setSchemes(data);
      setError(null);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar este esquema?')) return;
    try {
      await SchemeService.delete(id);
      load();
    } catch (e) {
      setError(e.message);
    }
  };

  const workStyleColors = {
    SheetWork: 'primary',
    WorkAndTurn: 'warning',
    Perfecting: 'success',
    FlatWork: 'default',
  };

  const workStyleLabels = {
    SheetWork: 'Normal (2 pasadas)',
    WorkAndTurn: 'Tira/Retira',
    Perfecting: 'Retiración',
    FlatWork: '1 Cara',
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '40vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box className="fade-in">
      <Box className="page-header">
        <Typography variant="h4">
          📋 Catálogo de Esquemas CIP4
          {showComponentNames && (
            <Typography component="span" sx={{ ml: 1, fontSize: '0.7rem', color: 'text.secondary', fontFamily: 'monospace' }}>
              [SchemesCatalog]
            </Typography>
          )}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Esquemas de imposición estándar CIP4 y personalizados
        </Typography>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Box sx={{ mb: 2 }}>
        <Typography variant="body2" color="text.secondary">
          {schemes.length} esquemas en el catálogo
        </Typography>
      </Box>

      <Grid container spacing={2}>
        {schemes.map(scheme => (
          <Grid item xs={12} sm={6} md={4} lg={3} key={scheme.id}>
            <Card sx={{
              height: '100%', display: 'flex', flexDirection: 'column',
              transition: 'all 0.3s',
              '&:hover': { transform: 'translateY(-4px)', boxShadow: '0 0 20px rgba(99,102,241,0.15)' }
            }}>
              <CardContent sx={{ flex: 1 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1.5 }}>
                  <Typography variant="h6" sx={{ fontWeight: 700, fontSize: '16px' }}>
                    {scheme.name}
                  </Typography>
                  <Box>
                    <Tooltip title="Vista previa">
                      <IconButton size="small" onClick={() => { setPreviewScheme(scheme); setShowPreview(true); }}>
                        <VisibilityIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    {!scheme.id.startsWith('CIP4_') && (
                      <Tooltip title="Eliminar">
                        <IconButton size="small" color="error" onClick={() => handleDelete(scheme.id)}>
                          <DeleteIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    )}
                  </Box>
                </Box>

                <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mb: 1.5 }}>
                  <Chip label={`${scheme.pages_per_sheet} pág`} size="small" color="primary" variant="outlined" />
                  <Chip label={`${scheme.cols}×${scheme.rows}`} size="small" variant="outlined" />
                  <Chip
                    label={workStyleLabels[scheme.work_style] || scheme.work_style}
                    size="small"
                    color={workStyleColors[scheme.work_style] || 'default'}
                    variant="filled"
                    sx={{ fontSize: '10px' }}
                  />
                </Box>

                {scheme.description && (
                  <Typography variant="caption" color="text.secondary" sx={{
                    display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical',
                    overflow: 'hidden', lineHeight: 1.4
                  }}>
                    {scheme.description}
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Preview dialog */}
      <Dialog open={showPreview} onClose={() => setShowPreview(false)} maxWidth="md" fullWidth>
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <ViewQuiltIcon />
            Vista Previa: {previewScheme?.name}
          </Box>
        </DialogTitle>
        <DialogContent>
          {previewScheme && (
            <Box sx={{ py: 2 }}>
              <Grid container spacing={2} sx={{ mb: 3 }}>
                <Grid item xs={4}>
                  <Typography variant="caption" color="text.secondary">Páginas/pliego</Typography>
                  <Typography variant="h6">{previewScheme.pages_per_sheet}</Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="caption" color="text.secondary">Disposición</Typography>
                  <Typography variant="h6">{previewScheme.cols}×{previewScheme.rows}</Typography>
                </Grid>
                <Grid item xs={4}>
                  <Typography variant="caption" color="text.secondary">Work Style</Typography>
                  <Typography variant="h6">{previewScheme.work_style}</Typography>
                </Grid>
              </Grid>

              <Box sx={{ display: 'flex', justifyContent: 'center' }}>
                <Box className="sheet-preview-container">
                  {(() => {
                    const cfg = previewScheme.config || {};
                    const sangrado = cfg.sangrado || 3;
                    const pinzas = cfg.pinzas || 10;
                    const barraColor = cfg.tira_control || 10;
                    const medV = cfg.medianiles_verticales || [];
                    const medH = cfg.medianiles_horizontales || [];
                    const margenLat = 5;
                    const pW = 210 + sangrado * 2;
                    const pH = 297 + sangrado * 2;
                    const totalMedV = medV.reduce((s, v) => s + v, 0);
                    const totalMedH = medH.reduce((s, v) => s + v, 0);
                    const cols = previewScheme.cols;
                    const rows = previewScheme.rows;
                    const isWT = previewScheme.work_style === 'WorkAndTurn';
                    const wCols = isWT ? cols * 2 : cols;
                    const wMed = isWT ? totalMedV * 2 + 20 : totalMedV;
                    const anchoPliego = pW * wCols + wMed + margenLat * 2 + 40;
                    const altoPliego = pH * rows + totalMedH + pinzas + barraColor + 30;

                    return (
                      <SheetPreview
                        anchoPliego={anchoPliego}
                        altoPliego={altoPliego}
                        anchoPagina={210}
                        altoPagina={297}
                        paginasAncho={cols}
                        paginasAlto={rows}
                        sangrado={sangrado}
                        pinzas={pinzas}
                        barraColor={barraColor}
                        margenLateral={margenLat}
                        esTiraRetira={isWT}
                        sheetType={previewScheme.work_style || 'SheetWork'}
                        pageLayout={previewScheme.page_layout}
                        esquemaNombre={previewScheme.name}
                        medianil={5}
                        medianilV={medV.length > 0 ? medV : null}
                        medianilH={medH.length > 0 ? medH : null}
                        schemeConfig={cfg}
                        pageRotations={previewScheme.page_rotations}
                      />
                    );
                  })()}
                </Box>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowPreview(false)}>Cerrar</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default SchemesCatalog;
