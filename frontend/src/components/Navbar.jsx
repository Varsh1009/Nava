import { NavLink } from "react-router-dom";

const links = [
  { to: "/", label: "Dashboard", icon: "🌙" },
  { to: "/nutrition", label: "Nutrition", icon: "🍽️" },
  { to: "/workout", label: "Workout", icon: "💪" },
  { to: "/tracker", label: "Tracker", icon: "📊" },
  { to: "/chat", label: "Ask Nava", icon: "💬" },
];

export default function Navbar({ onLogout }) {
  return (
    <>
      {/* Top bar */}
      <nav className="sticky top-0 z-50 bg-gray-950/80 backdrop-blur-xl border-b border-white/5">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          <span className="text-xl font-bold bg-gradient-to-r from-violet-400 via-blue-400 to-emerald-400 bg-clip-text text-transparent">
            Nava
          </span>
          <button onClick={onLogout} className="text-xs text-gray-500 hover:text-gray-300 transition">
            Reset
          </button>
        </div>
      </nav>

      {/* Bottom tab bar (mobile-friendly) */}
      <div className="fixed bottom-0 left-0 right-0 z-50 bg-gray-950/90 backdrop-blur-xl border-t border-white/5">
        <div className="max-w-lg mx-auto flex justify-around py-2">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === "/"}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 px-3 py-1 rounded-lg transition text-xs ${
                  isActive ? "text-violet-400" : "text-gray-500 hover:text-gray-300"
                }`
              }
            >
              <span className="text-lg">{l.icon}</span>
              <span>{l.label}</span>
            </NavLink>
          ))}
        </div>
      </div>
    </>
  );
}