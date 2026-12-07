import { useDispatch, useSelector } from "react-redux";
import api from "../config/axios";
import { clearUser } from "../redux/slices/authSlice";

export default function Home() {
  const { user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();

  const handleLogout = async () => {
    try {
      await api.get("/auth/logout");
      dispatch(clearUser());
    } catch (err) {
      console.error("Logout error:", err);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex flex-col items-center justify-center p-6">
      <div className="max-w-lg w-full bg-zinc-900 border border-zinc-800 rounded-2xl p-6 flex items-center justify-between">
        <div className="flex items-center gap-4">
          {user?.avatar && (
            <img
              src={user.avatar}
              alt={user.name}
              className="w-12 h-12 rounded-full border border-zinc-700"
            />
          )}
          <div>
            <h2 className="font-semibold text-lg text-white">{user?.name}</h2>
            <p className="text-xs text-zinc-400">{user?.email}</p>
            <span className="inline-block mt-1 text-xs px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              Credits: {user?.credits}
            </span>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="px-4 py-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 text-sm cursor-pointer transition"
        >
          Logout
        </button>
      </div>
    </div>
  );
}
