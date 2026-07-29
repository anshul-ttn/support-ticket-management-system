import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import { ErrorToastProvider } from './components/ErrorToast';
import { CurrentUserProvider } from './context/CurrentUserContext';
import TicketCreate from './pages/TicketCreate';
import TicketDetail from './pages/TicketDetail';
import TicketList from './pages/TicketList';

export default function App() {
  return (
    <ErrorToastProvider>
      <CurrentUserProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Layout />}>
              <Route index element={<TicketList />} />
              <Route path="tickets/new" element={<TicketCreate />} />
              <Route path="tickets/:id" element={<TicketDetail />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </CurrentUserProvider>
    </ErrorToastProvider>
  );
}
