import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useState, useEffect } from "react";
import Onboarding from "./pages/Onboarding";
import Dashboard from "./pages/Dashboard";
import Nutrition from "./pages/Nutrition";
import Workout from "./pages/Workout";
import Tracker from "./pages/Tracker";
import Chat from "./pages/Chat";
import Navbar from "./components/Navbar";

export default function App() {
  const [userId, setUserId] = useState(() => localStorage.getItem("nava_uid"));

  const handleOnboarded = (id) => {
    localStorage.setItem("nava_uid", id);
    setUserId(id);
  };

  const handleLogout = () => {
    localStorage.removeItem("nava_uid");
    setUserId(null);
  };

  if (!userId) return <Onboarding onComplete={handleOnboarded} />;

  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-950 text-gray-100">
        <Navbar onLogout={handleLogout} />
        <main className="max-w-6xl mx-auto px-4 pb-24">
          <Routes>
            <Route path="/" element={<Dashboard userId={userId} />} />
            <Route path="/nutrition" element={<Nutrition userId={userId} />} />
            <Route path="/workout" element={<Workout userId={userId} />} />
            <Route path="/tracker" element={<Tracker userId={userId} />} />
            <Route path="/chat" element={<Chat userId={userId} />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}