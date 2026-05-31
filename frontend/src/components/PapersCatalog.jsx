import React, { useState, useEffect } from 'react';
import {
  Box, Typography, Card, Button, Alert, CircularProgress,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Paper, IconButton, Dialog, DialogTitle, DialogContent, DialogActions,
  TextField, Grid, Tooltip
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import DescriptionIcon from '@mui/icons-material/Description';
import PaperService from '../services/paperService';
import useShowComponentNames from '../hooks/useShowComponentNames';

const PapersCatalog = () => {
  const showComponentNames = useShowComponentNames();
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [editOpen, setEditOpen] = useState(false);
  const [editData, setEditData] = useState(null);

  const load = async () => {
    try {
      setLoading(true);
      setPapers(await PaperService.getAll());
      setError(null);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, []);

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar este papel?')) return;
    try { await PaperService.delete(id); load(); }
    catch (e) { setError(e.message); }
  };

  const handleSave = async () => {
    try {
      if (editData.isNew) {
        await PaperService.create(editData);
      } else {
        await PaperService.update(editData.id, editData);
      }
      setEditOpen(false);
      load();
    } catch (e) { setError(e.message); }
  };

  const openCreate = () => {
    setEditData({
      isNew: true,
      id: `paper_${Date.now()}`,
      name: '', width: 700, height: 1000, grammage: 90, price_per_1000: 0
    });
    setEditOpen(true);
  };

  if (loading) return <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}><CircularProgress /></Box>;

  return (
    <Box className="fade-in">
      <Box className="page-header" sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="h4">
            📃 Papeles
            {showComponentNames && <Typography component="span" sx={{ ml: 1, fontSize: '0.7rem', color: 'text.secondary', fontFamily: 'monospace' }}>[PapersCatalog]</Typography>}
          </Typography>
          <Typography variant="body2" color="text.secondary">Catálogo de formatos de papel</Typography>
        </Box>
        <Button variant="contained" startIcon={<AddIcon />} onClick={openCreate}>Nuevo Papel</Button>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      {papers.length === 0 ? (
        <Card sx={{ p: 4, textAlign: 'center' }}>
          <DescriptionIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
          <Typography color="text.secondary">No hay papeles. Añade uno o importa desde Imprenta.</Typography>
        </Card>
      ) : (
        <TableContainer component={Paper} sx={{ background: 'transparent' }}>
          <Table className="data-table">
            <TableHead>
              <TableRow>
                <TableCell>Nombre</TableCell>
                <TableCell>Dimensiones</TableCell>
                <TableCell>Gramaje</TableCell>
                <TableCell>Precio/1000</TableCell>
                <TableCell align="right">Acciones</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {papers.map(p => (
                <TableRow key={p.id}>
                  <TableCell><Typography sx={{ fontWeight: 600 }}>{p.name}</Typography></TableCell>
                  <TableCell>{p.width}×{p.height} mm</TableCell>
                  <TableCell>{p.grammage ? `${p.grammage} g/m²` : '—'}</TableCell>
                  <TableCell>{p.price_per_1000 > 0 ? `${p.price_per_1000} €` : '—'}</TableCell>
                  <TableCell align="right">
                    <Tooltip title="Editar"><IconButton size="small" onClick={() => { setEditData(p); setEditOpen(true); }}><EditIcon fontSize="small" /></IconButton></Tooltip>
                    <Tooltip title="Eliminar"><IconButton size="small" color="error" onClick={() => handleDelete(p.id)}><DeleteIcon fontSize="small" /></IconButton></Tooltip>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      <Dialog open={editOpen} onClose={() => setEditOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editData?.isNew ? 'Nuevo Papel' : 'Editar Papel'}</DialogTitle>
        <DialogContent>
          {editData && (
            <Grid container spacing={2} sx={{ mt: 0.5 }}>
              <Grid item xs={12}><TextField fullWidth label="Nombre" value={editData.name} onChange={e => setEditData({...editData, name: e.target.value})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Ancho (mm)" type="number" value={editData.width} onChange={e => setEditData({...editData, width: parseFloat(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Alto (mm)" type="number" value={editData.height} onChange={e => setEditData({...editData, height: parseFloat(e.target.value)})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Gramaje (g/m²)" type="number" value={editData.grammage || ''} onChange={e => setEditData({...editData, grammage: parseInt(e.target.value) || null})} /></Grid>
              <Grid item xs={6}><TextField fullWidth label="Precio/1000 (€)" type="number" value={editData.price_per_1000 || ''} onChange={e => setEditData({...editData, price_per_1000: parseFloat(e.target.value) || 0})} /></Grid>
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

export default PapersCatalog;
