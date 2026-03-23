import { Route, Routes } from "react-router-dom";
import HomePage from "./pages/HomePage";
import FailurePage from "./pages/FailurePage";
import TypePage from "./pages/TypePage";

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/failure" element={<FailurePage />} />
      <Route path="/type" element={<TypePage />} />
    </Routes>
  );
}

export default App;
