import '@design/styles/tokens.css';
import '@design/styles/components.css';
import './app.css';
import { QueryClientProvider } from '@tanstack/react-query';
import { StrictMode } from 'react';
import { I18nProvider } from 'react-aria-components';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Route, Routes } from 'react-router';
import { queryClient } from './data/view';
import { Blank } from './screens/Blank';

const root = document.getElementById('root');
if (!root) throw new Error('no #root');

createRoot(root).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      {/* fa-IR makes React Aria's controls work right to left. */}
      <I18nProvider locale="fa-IR">
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Blank />} />
            <Route path="/house" element={<Blank />} />
            <Route path="/chores" element={<Blank />} />
            <Route path="/join/:code" element={<Blank />} />
          </Routes>
        </BrowserRouter>
      </I18nProvider>
    </QueryClientProvider>
  </StrictMode>,
);
