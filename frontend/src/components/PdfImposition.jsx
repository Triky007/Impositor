import React, { useState } from 'react';
import {
  Box, Typography, Card, CardContent, Button, Alert, CircularProgress,
  Grid, Chip, LinearProgress
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import DownloadIcon from '@mui/icons-material/Download';
import PdfService from '../services/pdfService';
import useShowComponentNames from '../hooks/useShowComponentNames';

const PdfImposition = () => {
  const showComponentNames = useShowComponentNames();
  const [uploading, setUploading] = useState(false);
  const [uploadedPdf, setUploadedPdf] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [generatedFiles, setGeneratedFiles] = useState([]);
  const [error, setError] = useState(null);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    setError(null);

    try {
      const result = await PdfService.upload(file);
      setUploadedPdf(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleGenerate = async () => {
    if (!uploadedPdf) return;

    setGenerating(true);
    setError(null);

    try {
      // Default F8-7 layout for demo
      const result = await PdfService.generate({
        source_filename: uploadedPdf.filename,
        sheet_width_mm: 700,
        sheet_height_mm: 1000,
        page_width_mm: uploadedPdf.page_width_mm || 210,
        page_height_mm: uploadedPdf.page_height_mm || 297,
        front_layout: [8, 1, 5, 4],
        back_layout: [6, 3, 7, 2],
        rows: 2,
        cols: 2,
        config: { work_style: 'SheetWork', sangrado: 3 }
      });
      setGeneratedFiles(result.files || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <Box className="fade-in">
      <Box className="page-header">
        <Typography variant="h4">
          📄 Imposición PDF
          {showComponentNames && <Typography component="span" sx={{ ml: 1, fontSize: '0.7rem', color: 'text.secondary', fontFamily: 'monospace' }}>[PdfImposition]</Typography>}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Sube un PDF y genera pliegos de imposición
        </Typography>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Grid container spacing={3}>
        {/* Upload */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <CloudUploadIcon fontSize="small" /> Subir PDF
              </Typography>

              <Box
                sx={{
                  border: '2px dashed rgba(99,102,241,0.3)',
                  borderRadius: 2,
                  p: 4,
                  textAlign: 'center',
                  cursor: 'pointer',
                  transition: 'all 0.3s',
                  '&:hover': { borderColor: 'rgba(99,102,241,0.6)', bgcolor: 'rgba(99,102,241,0.04)' }
                }}
                component="label"
              >
                <input type="file" accept=".pdf" hidden onChange={handleUpload} />
                {uploading ? (
                  <CircularProgress />
                ) : (
                  <>
                    <PictureAsPdfIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
                    <Typography color="text.secondary">
                      Arrastra un PDF aquí o haz clic para seleccionar
                    </Typography>
                  </>
                )}
              </Box>

              {uploadedPdf && (
                <Box sx={{ mt: 2, p: 2, bgcolor: 'rgba(16,185,129,0.08)', borderRadius: 2, border: '1px solid rgba(16,185,129,0.2)' }}>
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#10b981' }}>
                    ✅ PDF cargado
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                    {uploadedPdf.original_name} — {uploadedPdf.page_count} páginas
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {uploadedPdf.page_width_mm}×{uploadedPdf.page_height_mm} mm
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Generate */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
                <PictureAsPdfIcon fontSize="small" /> Generar Imposición
              </Typography>

              <Button
                fullWidth variant="contained" size="large"
                disabled={!uploadedPdf || generating}
                onClick={handleGenerate}
                startIcon={generating ? <CircularProgress size={18} color="inherit" /> : <PictureAsPdfIcon />}
                sx={{ py: 1.5, mb: 2 }}
              >
                {generating ? 'Generando...' : 'Generar Pliegos PDF'}
              </Button>

              {generatedFiles.length > 0 && (
                <Box>
                  <Typography variant="subtitle2" sx={{ mb: 1, fontWeight: 700 }}>
                    Archivos generados:
                  </Typography>
                  {generatedFiles.map((file, i) => (
                    <Box key={i} sx={{
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                      p: 1.5, mb: 1, borderRadius: 1.5,
                      border: '1px solid rgba(99,102,241,0.15)',
                      bgcolor: 'rgba(99,102,241,0.04)'
                    }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <PictureAsPdfIcon fontSize="small" sx={{ color: '#ef4444' }} />
                        <Typography variant="body2" sx={{ fontWeight: 500 }}>
                          {file.filename}
                        </Typography>
                        <Chip label={file.type} size="small" variant="outlined" />
                      </Box>
                      <Button
                        size="small" startIcon={<DownloadIcon />}
                        href={PdfService.getDownloadUrl(file.filename)}
                        target="_blank"
                      >
                        Descargar
                      </Button>
                    </Box>
                  ))}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default PdfImposition;
