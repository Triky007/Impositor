import React from 'react';
import { BrowserRouter, Routes, Route, NavLink, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import CalculateIcon from '@mui/icons-material/Calculate';
import ViewQuiltIcon from '@mui/icons-material/ViewQuilt';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import PrintIcon from '@mui/icons-material/Print';
import DescriptionIcon from '@mui/icons-material/Description';
import ImpositionCalculator from './components/ImpositionCalculator';
import SchemesCatalog from './components/SchemesCatalog';
import PdfImposition from './components/PdfImposition';
import MachinesCatalog from './components/MachinesCatalog';
import PapersCatalog from './components/PapersCatalog';
import './index.css';

const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#6366f1', light: '#818cf8', dark: '#4f46e5' },
    secondary: { main: '#06b6d4', light: '#22d3ee', dark: '#0891b2' },
    background: { default: '#0a0e1a', paper: '#1a1f35' },
    success: { main: '#10b981' },
    warning: { main: '#f59e0b' },
    error: { main: '#ef4444' },
    text: { primary: '#f1f5f9', secondary: '#94a3b8' },
  },
  typography: {
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
    h4: { fontWeight: 700, letterSpacing: '-0.5px' },
    h5: { fontWeight: 700, letterSpacing: '-0.5px' },
    h6: { fontWeight: 600 },
  },
  shape: { borderRadius: 12 },
  components: {
    MuiButton: {
      styleOverrides: {
        root: { textTransform: 'none', fontWeight: 600 },
        containedPrimary: {
          background: 'linear-gradient(135deg, #6366f1 0%, #06b6d4 100%)',
          '&:hover': { background: 'linear-gradient(135deg, #818cf8 0%, #22d3ee 100%)' },
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          borderColor: 'rgba(99, 102, 241, 0.15)',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          background: 'linear-gradient(145deg, rgba(26, 31, 53, 0.9) 0%, rgba(17, 24, 39, 0.95) 100%)',
          border: '1px solid rgba(99, 102, 241, 0.15)',
          backdropFilter: 'blur(10px)',
        },
      },
    },
    MuiTextField: {
      defaultProps: { size: 'small' },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
          background: '#1a1f35',
          border: '1px solid rgba(99, 102, 241, 0.2)',
        },
      },
    },
  },
});

const navItems = [
  { label: 'Calculadora', path: '/calculator', icon: <CalculateIcon />, section: 'Imposición' },
  { label: 'Esquemas CIP4', path: '/schemes', icon: <ViewQuiltIcon />, section: 'Imposición' },
  { label: 'Imposición PDF', path: '/pdf', icon: <PictureAsPdfIcon />, section: 'Imposición' },
  { label: 'Máquinas', path: '/machines', icon: <PrintIcon />, section: 'Catálogos' },
  { label: 'Papeles', path: '/papers', icon: <DescriptionIcon />, section: 'Catálogos' },
];

function Sidebar() {
  let currentSection = '';

  return (
    <nav className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <div className="sidebar-logo-icon">📐</div>
          <div className="sidebar-logo-text">
            <h1>Impositor</h1>
            <p>Imposición Offset</p>
          </div>
        </div>
      </div>
      <div className="sidebar-nav">
        {navItems.map((item) => {
          const showSection = item.section !== currentSection;
          if (showSection) currentSection = item.section;
          return (
            <React.Fragment key={item.path}>
              {showSection && <div className="nav-section-label">{item.section}</div>}
              <NavLink
                to={item.path}
                className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
              >
                <span className="nav-item-icon">{item.icon}</span>
                <span>{item.label}</span>
              </NavLink>
            </React.Fragment>
          );
        })}
      </div>
      <div style={{ padding: '16px 20px', borderTop: '1px solid var(--border-color)' }}>
        <div style={{ fontSize: '10px', color: 'var(--text-muted)' }}>
          Impositor v1.0.0
        </div>
      </div>
    </nav>
  );
}

export default function App() {
  return (
    <ThemeProvider theme={darkTheme}>
      <CssBaseline />
      <BrowserRouter>
        <div className="app-layout">
          <Sidebar />
          <main className="main-content">
            <Routes>
              <Route path="/" element={<Navigate to="/calculator" replace />} />
              <Route path="/calculator" element={<ImpositionCalculator />} />
              <Route path="/schemes" element={<SchemesCatalog />} />
              <Route path="/pdf" element={<PdfImposition />} />
              <Route path="/machines" element={<MachinesCatalog />} />
              <Route path="/papers" element={<PapersCatalog />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </ThemeProvider>
  );
}
