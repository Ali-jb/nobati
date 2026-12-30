// Which screen opens (SCREEN-1). The view decides, never the screens themselves.
import { Navigate, Route, Routes } from 'react-router';
import { useView } from './data/view';
import { Blank } from './screens/Blank';
import { DemoBar, Home } from './screens/home';
import { Create, Join, Setup, Start } from './screens/setup';

export function App() {
  const { view } = useView();
  if (view === undefined) return <Blank />;
  const inRealHouse = view !== null && !view.demo;
  const toOwnHouse = <Navigate to="/" replace />;
  const own = view === null ? <Start /> : view.step === 'home' ? <Home /> : <Setup />;
  return (
    <>
      <DemoBar />
      <Routes>
        <Route path="/join/:code" element={inRealHouse ? toOwnHouse : <Join />} />
        <Route path="/create" element={inRealHouse ? toOwnHouse : <Create />} />
        <Route path="*" element={own} />
      </Routes>
    </>
  );
}
