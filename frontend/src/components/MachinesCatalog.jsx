import React, { useState, useEffect } from 'react';
import {
  Box, Typography, Card, CardContent, Button, Alert, CircularProgress,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Paper, Chip, IconButton, Dialog, DialogTitle, DialogContent, DialogActions,
  TextField, Grid, Tooltip
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import PrintIcon from '@mui/icons-material/Print';
import MachineService from '../services/machineService';
import useShowComponentNames from '../hooks/useShowComponentNames';

const MachinesCatalog = () => {
  const showComponentNames = useShowComponentNames();
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editOpen, setEditOpen] = useState(false);
  const [editData, setEditData] = useState(null);

  const load = async () => {
    try {
      setLoading(true);
      setMachines(await MachineService.getAll());
      setError(null);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, []);

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar esta máquina?')) return;
    try { await MachineService.delete(id); load(); }
    catch (e) { setError(e.message); }
  };

  const handleSave = async () => {
    try {
      if (editData.isNew) {
        await MachineService.create(editData);
      } else {
        await MachineService.update(editData.id, editData);
      }
      setEditOpen(false);
      load();
    } catch (e) { setError(e.message); }
  };

  const openCreate = () => {
    setEditData({
      isNew: true,
      id: `machine_${Date.now()}`,
      name: '', type: 'Offset', print_units: 4,
      max_sheet_width: 720, max_sheet_height: 1020,
      min_sheet_width: 200, min_sheet_height: 200,
      sheets_per_hour: 10000, setup_time: 15, hourly_cost: 80,
      maculatura: 100, maculatura_avanzada: false,
    });
    setEditOpen(true);
  };

  if (loading) return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;

  return (
    <Box className="fade-in">
      <Box className="page-header" sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="h4">
            🖨️ Máquinas
            {showComponentNames && <Typography component="span" sx={{ ml: 1, fontSize: '0.7rem', color: 'text.secondary', fontFamily: 'monospace' }}>[MachinesCatalog]</Typography>}
          </Typography>
          <Typography variant="body2" color="text.secondary">Catálogo de máquinas offset y digital</Typography>
        </Box>
        <Button variant="contained" startIcon={<AddIcon />} onClick={openCreate}>Nueva Máquina</Button>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      {machines.length === 0 ? (
        <Card sx={{ p: 4, textAlign: 'center' }}>
          <PrintIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
          <Typography color="text.secondary">No hay máquinas. Añade una o importa desde Imprenta.</Typography>
        </Card>
      ) : (
        <TableContainer component={Paper} sx={{ background: 'transparent' }}>
          <Table className="data-table">
            <TableHead>
              <TableRow>
                <TableCell>Nombre</TableCell>
                <TableCell>Tipo</TableCell>
                <TableCell>Cuerpos</TableCell>
                <TableCell>Pliego máx.</TableCell>
                <TableCell>Vel.</TableCell>
                <TableCell>€/h</TableCell>
                <TableCell>Maculatura</TableCell>
                <TableCell align="right">Acciones</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {machines.map(m => (
                <TableRow key={m.id}>
                  <TableCell><Typography sx={{ fontWeight: 600 }}>{m.name}</Typography></TableCell>
                  <TableCell><Chip label={m.type} size="small" color={m.type === 'Offset' ? 'primary' : 'secondary'} /></TableCell>
                  <TableCell>{m.print_units}</TableCell>
                  <TableCell>{m.max_sheet_width}×{m.max_sheet_height}mm</TableCell>
                  <TableCell>{m.sheets_per_hour?.toLocaleString()} pl/h</TableCell>
                  <TableCell>{m.hourly_cost} €</TableCell>
                  <TableCell>{m.maculatura}</TableCell>
                  <TableCell align="right">
                    <Tooltip title="Editar"><IconButton size="small" onClick={() => { setEditData(m); setEditOpen(true); }}><EditIcon fontSize="small" /></IconButton></Tooltip>
                    <Tooltip title="Eliminar"><IconButton size="small" color="error" onClick={() => handleDelete(m.id)}><DeleteIcon fontSize="small" /></IconButton></Tooltip>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      {/* Edit dialog */}
      <Dialog open={editOpen} onClose={() => setEditOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editData?.isNew ? 'Nueva Máquina' : 'Editar Máquina'}</DialogTitle>
        <DialogContent>
          {editData && (
            <Grid container spacing={2} sx={{ mt: 0.5 }}>
              <Grid item xs={12}><TextField fullWidth label="Nombre" value={editData.name} onChange={e => setEditData({...editData, name: e.target.value})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Tipo" value={editData.type} onChange={e => setEditData({...editData, type: e.target.value})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Cuerpos" type="number" value={editData.print_units} onChange={e => setEditData({...editData, print_units: parseInt(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Pliego máx. ancho (mm)" type="number" value={editData.max_sheet_width} onChange={e => setEditData({...editData, max_sheet_width: parseFloat(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Pliego máx. alto (mm)" type="number" value={editData.max_sheet_height} onChange={e => setEditData({...editData, max_sheet_height: parseFloat(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Pliegos/hora" type="number" value={editData.sheets_per_hour} onChange={e => setEditData({...editData, sheets_per_hour: parseInt(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="€/hora" type="number" value={editData.hourly_cost} onChange={e => setEditData({...editData, hourly_cost: parseFloat(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Tiempo arreglo (min)" type="number" value={editData.setup_time} onChange={e => setEditData({...editData, setup_time: parseInt(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Maculatura" type="number" value={editData.maculatura} onChange={e => setEditData({...editData, maculatura: parseInt(e.target.value)})} /></Grid>
            </Grid>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setEditOpen(false)}>Cancelar</Button>
          <Button variant="contained" onClick={handleSave}>Guardar</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default MachinesCatalog;
