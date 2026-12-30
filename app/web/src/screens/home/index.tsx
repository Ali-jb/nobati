// The home of a house that has started: three tabs.
import { Navigate, Route, Routes } from 'react-router';
import { Chores } from './Chores';
import { House } from './House';
import { Week } from './week/Week';
import './home.css';

export { DemoBar } from './DemoBar';

export function Home() {
  return (
    <Routes>
      <Route path="/" element={<Week />} />
      <Route path="/house" element={<House />} />
      <Route path="/chores" element={<Chores />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
