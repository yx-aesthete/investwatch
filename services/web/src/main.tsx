import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { CaseReport } from './components/CaseReport';
import './styles.css';

const reportParam = new URLSearchParams(window.location.search).get('notatka');
const reportId = reportParam && /^\d+$/.test(reportParam) ? Number(reportParam) : null;

const rootElement = document.getElementById('root');
if (rootElement) {
  createRoot(rootElement).render(
    <StrictMode>
      {reportId ? <CaseReport id={reportId} /> : <App />}
    </StrictMode>,
  );
}
