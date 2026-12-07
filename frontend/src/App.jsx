import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import api from "./config/axios";
import { setUser, clearUser } from "./redux/slices/authSlice";
import Login from "./pages/Login";
import Home from "./pages/Home";

export default function App() {
  const { user, loading } = useSelector((state) => state.auth);
  const dispatch = useDispatch();

  useEffect(() => {
    const fetchCurrentUser = async () => {
      try {
        const res = await api.get("/me");
        dispatch(setUser(res.data.user));
      } catch {
        dispatch(clearUser());
      }
    };
    fetchCurrentUser();
  }, [dispatch]);

  if (loading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex items-center justify-center text-zinc-400 text-sm">
        Loading Cortex AI...
      </div>
    );
  }

  return user ? <Home /> : <Login />;
}
