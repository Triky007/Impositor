import React, { useState, useEffect } from 'react';
import {
  Box, Grid, TextField, Button, Typography, Card, CardContent, Chip,
  FormControl, InputLabel, Select, MenuItem, Alert, CircularProgress,
  Divider, Collapse, IconButton, Tooltip, ToggleButtonGroup, ToggleButton
} from '@mui/material';
import CalculateIcon from '@mui/icons-material/Calculate';
import AutoFixHighIcon from '@mui/icons-material/AutoFixHigh';
import TuneIcon from '@mui/icons-material/Tune';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import SpeedIcon from '@mui/icons-material/Speed';
import ScienceIcon from '@mui/icons-material/Science';
import ImpositionService from '../services/impositionService';
import MachineService from '../services/machineService';
import PaperService from '../services/paperService';
import SheetPreview from './SheetPreview';
import useShowComponentNames from '../hooks/useShowComponentNames';

const ImpositionCalculator = () => {
  const showComponentNames = useShowComponentNames();

  // Form state
  const [numPaginas, setNumPaginas] = useState(16);
  const [copies, setCopies] = useState(1000);
  const [anchoPagina, setAnchoPagina] = useState(210);
  const [altoPagina, setAltoPagina] = useState(297);
  const [anchoPliego, setAnchoPliego] = useState(1000);
  const [altoPliego, setAltoPliego] = useState(700);
  const [frontColors, setFrontColors] = useState(4);
  const [backColors, setBackColors] = useState(4);
  const [bindingType, setBindingType] = useState('gathering');
  const [tipoPlegado, setTipoPlegado] = useState('cabezaPie');
  const [optimize, setOptimize] = useState(true);

  // Machine & Paper
  const [machines, setMachines] = useState([]);
  const [papers, setPapers] = useState([]);
  const [selectedMachine, setSelectedMachine] = useState('');
  const [selectedPaper, setSelectedPaper] = useState('');

  // Results
  const [phase1Result, setPhase1Result] = useState(null);
  const [phase2Result, setPhase2Result] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [selectedSchemePreview, setSelectedSchemePreview] = useState(null);

  useEffect(() => {
    MachineService.getAll().then(setMachines).catch(() => {});
    PaperService.getAll().then(setPapers).catch(() => {});
  }, []);

  // Auto-select paper dimensions
  useEffect(() => {
    if (selectedPaper) {
      const paper = papers.find(p => p.id === selectedPaper);
      if (paper) {
        setAnchoPliego(paper.width);
        setAltoPliego(paper.height);
      }
    }
  }, [selectedPaper, papers]);

  const handleCalculate = async () => {
    setLoading(true);
    setError(null);
    setPhase1Result(null);
    setPhase2Result(null);
    setSelectedSchemePreview(null);

    try {
      const machine = machines.find(m => m.id === selectedMachine);

      const result = await ImpositionService.auto({
        num_paginas: numPaginas,
        copies: copies,
        ancho_pagina: anchoPagina,
        alto_pagina: altoPagina,
        ancho_pliego: anchoPliego,
        alto_pliego: altoPliego,
        colors_front: frontColors,
        colors_back: backColors,
        binding_type: bindingType,
        machine_id: selectedMachine || undefined,
        paper_id: selectedPaper || undefined,
        optimize: optimize,
      });

      setPhase1Result(result.phase1);
      setPhase2Result(result.phase2);

      // Auto-select first scheme for preview
      if (result.phase1?.selected_schemes?.length > 0) {
        setSelectedSchemePreview(result.phase1.selected_schemes[0]);
      }
    } catch (err) {
      setError(err.message || 'Error al calcular imposición');
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (minutes) => {
    if (!minutes) return '0 min';
    if (minutes < 60) return `${Math.round(minutes)} min`;
    const h = Math.floor(minutes / 60);
    const m = Math.round(minutes % 60);
    return `${h}h ${m}min`;
  };

  return (
    <Box className="fade-in">
      <Box className="page-header">
        <Typography variant="h4">
          📐 Calculadora de Imposición
          {showComponentNames && (
            <Typography component="span" sx={{ ml: 1, fontSize: '0.7rem', color: 'text.secondary', fontFamily: 'monospace' }}>
              [ImpositionCalculator]
            </Typography>
          )}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Calcula la imposición óptima para tu trabajo de impresión offset
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* Left: Form */}
        <Grid item xs={12} md={5}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <TuneIcon fontSize="small" /> Especificaciones
              </Typography>

              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <TextField fullWidth label="Nº Páginas" type="number" value={numPaginas}
                    onChange={e => setNumPaginas(parseInt(e.target.value) || 0)} />
                </Grid>
                <Grid item xs={6}>
                  <TextField fullWidth label="Ejemplares" type="number" value={copies}
                    onChange={e => setCopies(parseInt(e.target.value) || 0)} />
                </Grid>

                <Grid item xs={12}>
                  <Divider sx={{ my: 0.5 }} />
                  <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                    PÁGINA (mm)
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <TextField fullWidth label="Ancho" type="number" value={anchoPagina}
                    onChange={e => setAnchoPagina(parseFloat(e.target.value) || 0)} />
                </Grid>
                <Grid item xs={6}>
                  <TextField fullWidth label="Alto" type="number" value={altoPagina}
                    onChange={e => setAltoPagina(parseFloat(e.target.value) || 0)} />
                </Grid>

                <Grid item xs={12}>
                  <Divider sx={{ my: 0.5 }} />
                  <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                    PLIEGO (mm)
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <TextField fullWidth label="Ancho" type="number" value={anchoPliego}
                    onChange={e => setAnchoPliego(parseFloat(e.target.value) || 0)} />
                </Grid>
                <Grid item xs={6}>
                  <TextField fullWidth label="Alto" type="number" value={altoPliego}
                    onChange={e => setAltoPliego(parseFloat(e.target.value) || 0)} />
                </Grid>

                <Grid item xs={12}>
                  <Divider sx={{ my: 0.5 }} />
                  <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                    COLORES
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth size="small">
                    <InputLabel>Anverso</InputLabel>
                    <Select value={frontColors} label="Anverso" onChange={e => setFrontColors(e.target.value)}>
                      {[0,1,2,3,4].map(c => <MenuItem key={c} value={c}>{c === 0 ? 'Sin tinta' : `${c} color${c>1?'es':''}`}</MenuItem>)}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth size="small">
                    <InputLabel>Reverso</InputLabel>
                    <Select value={backColors} label="Reverso" onChange={e => setBackColors(e.target.value)}>
                      {[0,1,2,3,4].map(c => <MenuItem key={c} value={c}>{c === 0 ? 'Sin tinta' : `${c} color${c>1?'es':''}`}</MenuItem>)}
                    </Select>
                  </FormControl>
                </Grid>

                {/* Advanced */}
                <Grid item xs={12}>
                  <Box sx={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}
                    onClick={() => setShowAdvanced(!showAdvanced)}>
                    <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                      OPCIONES AVANZADAS
                    </Typography>
                    <IconButton size="small">
                      {showAdvanced ? <ExpandLessIcon fontSize="small" /> : <ExpandMoreIcon fontSize="small" />}
                    </IconButton>
                  </Box>
                </Grid>

                <Grid item xs={12}>
                  <Collapse in={showAdvanced}>
                    <Grid container spacing={2}>
                      <Grid item xs={12}>
                        <FormControl fullWidth size="small">
                          <InputLabel>Máquina</InputLabel>
                          <Select value={selectedMachine} label="Máquina" onChange={e => setSelectedMachine(e.target.value)}>
                            <MenuItem value="">Ninguna (manual)</MenuItem>
                            {machines.map(m => <MenuItem key={m.id} value={m.id}>{m.name}</MenuItem>)}
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid item xs={12}>
                        <FormControl fullWidth size="small">
                          <InputLabel>Papel</InputLabel>
                          <Select value={selectedPaper} label="Papel" onChange={e => setSelectedPaper(e.target.value)}>
                            <MenuItem value="">Ninguno (manual)</MenuItem>
                            {papers.map(p => <MenuItem key={p.id} value={p.id}>{p.name} ({p.width}×{p.height}mm)</MenuItem>)}
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid item xs={12}>
                        <FormControl fullWidth size="small">
                          <InputLabel>Encuadernación</InputLabel>
                          <Select value={bindingType} label="Encuadernación" onChange={e => setBindingType(e.target.value)}>
                            <MenuItem value="none">Sin encuadernación</MenuItem>
                            <MenuItem value="gathering">Alzado (Gathering)</MenuItem>
                            <MenuItem value="collecting">Embuchado (Collecting)</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid item xs={12}>
                        <FormControl fullWidth size="small">
                          <InputLabel>Tipo de plegado</InputLabel>
                          <Select value={tipoPlegado} label="Tipo de plegado" onChange={e => setTipoPlegado(e.target.value)}>
                            <MenuItem value="cabezaCabeza">Cabeza con Cabeza</MenuItem>
                            <MenuItem value="cabezaPie">Cabeza con Pie</MenuItem>
                            <MenuItem value="piePie">Pie con Pie</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                    </Grid>
                  </Collapse>
                </Grid>

                {/* Optimization method */}
                <Grid item xs={12}>
                  <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600, mb: 1, display: 'block' }}>
                    MÉTODO DE OPTIMIZACIÓN
                  </Typography>
                  <ToggleButtonGroup
                    value={optimize ? 'dp' : 'greedy'}
                    exclusive
                    onChange={(_, v) => { if (v) setOptimize(v === 'dp'); }}
                    size="small"
                    fullWidth
                  >
                    <ToggleButton value="dp">
                      <ScienceIcon sx={{ mr: 0.5, fontSize: 16 }} /> Óptimo (DP)
                    </ToggleButton>
                    <ToggleButton value="greedy">
                      <SpeedIcon sx={{ mr: 0.5, fontSize: 16 }} /> Rápido (Greedy)
                    </ToggleButton>
                  </ToggleButtonGroup>
                </Grid>

                <Grid item xs={12}>
                  <Button
                    fullWidth variant="contained" size="large"
                    startIcon={loading ? <CircularProgress size={18} color="inherit" /> : <CalculateIcon />}
                    onClick={handleCalculate} disabled={loading}
                    sx={{ py: 1.5, fontSize: '14px', fontWeight: 700 }}
                  >
                    {loading ? 'Calculando...' : 'Calcular Imposición'}
                  </Button>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Right: Results */}
        <Grid item xs={12} md={7}>
          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

          {phase1Result && (
            <Box className="fade-in">
              {/* Stats */}
              <Grid container spacing={2} sx={{ mb: 3 }}>
                <Grid item xs={6} sm={3}>
                  <Box className="stat-card">
                    <Typography className="stat-value" sx={{ color: '#6366f1' }}>
                      {phase1Result.total_schemes}
                    </Typography>
                    <Typography className="stat-label">Pliegos</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box className="stat-card">
                    <Typography className="stat-value" sx={{ color: '#10b981' }}>
                      {phase1Result.total_pages}
                    </Typography>
                    <Typography className="stat-label">Páginas cubiertas</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box className="stat-card">
                    <Typography className="stat-value" sx={{ color: phase1Result.empty_pages > 0 ? '#f59e0b' : '#10b981' }}>
                      {phase1Result.empty_pages}
                    </Typography>
                    <Typography className="stat-label">Pág. vacías</Typography>
                  </Box>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Box className="stat-card">
                    <Typography className="stat-value" sx={{ color: '#06b6d4' }}>
                      {phase1Result.optimization_method === 'dynamic_programming' ? 'DP' : 'Greedy'}
                    </Typography>
                    <Typography className="stat-label">Método</Typography>
                  </Box>
                </Grid>
              </Grid>

              {/* Schemes selected */}
              <Card sx={{ mb: 3 }}>
                <CardContent>
                  <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                    <AutoFixHighIcon fontSize="small" sx={{ color: '#6366f1' }} /> Esquemas Seleccionados
                  </Typography>
                  {phase1Result.selected_schemes.map((scheme, idx) => (
                    <Box
                      key={idx}
                      onClick={() => setSelectedSchemePreview(scheme)}
                      sx={{
                        p: 2, mb: 1, borderRadius: 2,
                        border: selectedSchemePreview?.scheme_id === scheme.scheme_id
                          ? '1px solid rgba(99, 102, 241, 0.5)' : '1px solid rgba(99, 102, 241, 0.1)',
                        background: selectedSchemePreview?.scheme_id === scheme.scheme_id
                          ? 'rgba(99, 102, 241, 0.08)' : 'transparent',
                        cursor: 'pointer', transition: 'all 0.2s',
                        '&:hover': { borderColor: 'rgba(99, 102, 241, 0.3)', background: 'rgba(99, 102, 241, 0.05)' }
                      }}
                    >
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
                            {scheme.name}
                          </Typography>
                          <Chip label={scheme.work_style} size="small" color="primary" variant="outlined" />
                          <Chip label={`${scheme.pages_per_sheet} pág/pliego`} size="small" color="success" variant="outlined" />
                        </Box>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Chip label={`×${scheme.count}`} size="small" color="warning" />
                          <Typography variant="body2" color="text.secondary">
                            {scheme.aprovechamiento?.toFixed(1)}%
                          </Typography>
                        </Box>
                      </Box>
                    </Box>
                  ))}
                </CardContent>
              </Card>

              {/* Preview */}
              {selectedSchemePreview && selectedSchemePreview.page_layout && (
                <Card sx={{ mb: 3 }}>
                  <CardContent>
                    <Typography variant="h6" sx={{ mb: 2 }}>
                      Vista Previa: {selectedSchemePreview.name}
                    </Typography>
                    <Box sx={{ display: 'flex', justifyContent: 'center' }}>
                      <Box className="sheet-preview-container">
                        <SheetPreview
                          anchoPliego={anchoPliego}
                          altoPliego={altoPliego}
                          anchoPagina={anchoPagina}
                          altoPagina={altoPagina}
                          paginasAncho={selectedSchemePreview.cols}
                          paginasAlto={selectedSchemePreview.rows}
                          sangrado={3}
                          pinzas={10}
                          barraColor={10}
                          margenLateral={5}
                          esTiraRetira={selectedSchemePreview.work_style === 'WorkAndTurn'}
                          sheetType={selectedSchemePreview.work_style || 'SheetWork'}
                          pageLayout={selectedSchemePreview.page_layout}
                          esquemaNombre={selectedSchemePreview.name}
                          medianil={5}
                          medianilV={selectedSchemePreview.config?.medianiles_verticales?.length > 0 ? selectedSchemePreview.config.medianiles_verticales : null}
                          medianilH={selectedSchemePreview.config?.medianiles_horizontales?.length > 0 ? selectedSchemePreview.config.medianiles_horizontales : null}
                          schemeConfig={selectedSchemePreview.config}
                          pageRotations={selectedSchemePreview.page_rotations}
                          layoutRotated={selectedSchemePreview.layout_rotated}
                          tipoPlegado={tipoPlegado}
                          copiesH={selectedSchemePreview.copies_h || 1}
                          copiesV={selectedSchemePreview.copies_v || 1}
                        />
                      </Box>
                    </Box>
                  </CardContent>
                </Card>
              )}

              {/* Phase 2: Costs */}
              {phase2Result && (
                <Card className="fade-in">
                  <CardContent>
                    <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                      💰 Costes y Tiempos
                    </Typography>
                    <Grid container spacing={2}>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Pliegos Físicos</Typography>
                        <Typography variant="h6">{phase2Result.total_physical_sheets?.toLocaleString()}</Typography>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Planchas</Typography>
                        <Typography variant="h6">{phase2Result.total_plates}</Typography>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Maculatura</Typography>
                        <Typography variant="h6">{phase2Result.total_maculatura?.toLocaleString()}</Typography>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Papel Total</Typography>
                        <Typography variant="h6">{phase2Result.total_paper?.toLocaleString()}</Typography>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Tiempo Total</Typography>
                        <Typography variant="h6">{formatTime(phase2Result.total_time_minutes)}</Typography>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Coste Impresión</Typography>
                        <Typography variant="h6" sx={{ color: '#6366f1' }}>
                          {phase2Result.printing_cost?.toFixed(2)} €
                        </Typography>
                      </Grid>
                      {phase2Result.paper_cost !== null && (
                        <Grid item xs={6} sm={4}>
                          <Typography variant="caption" color="text.secondary">Coste Papel</Typography>
                          <Typography variant="h6" sx={{ color: '#06b6d4' }}>
                            {phase2Result.paper_cost?.toFixed(2)} €
                          </Typography>
                        </Grid>
                      )}
                      <Grid item xs={6} sm={4}>
                        <Typography variant="caption" color="text.secondary">Coste Total</Typography>
                        <Typography variant="h5" sx={{ fontWeight: 800, color: '#10b981' }}>
                          {phase2Result.total_cost?.toFixed(2)} €
                        </Typography>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              )}
            </Box>
          )}

          {!phase1Result && !loading && !error && (
            <Card sx={{ p: 6, textAlign: 'center', opacity: 0.6 }}>
              <CalculateIcon sx={{ fontSize: 64, mb: 2, color: 'text.secondary' }} />
              <Typography variant="h6" color="text.secondary">
                Introduce las especificaciones y pulsa "Calcular"
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                El motor de optimización seleccionará los esquemas CIP4 que minimizan el desperdicio
              </Typography>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  );
};

export default ImpositionCalculator;
