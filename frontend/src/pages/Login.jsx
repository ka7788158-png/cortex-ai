import { useState } from "react";
import { signInWithPopup } from "firebase/auth";
import { useDispatch } from "react-redux";
import { FcGoogle } from "react-icons/fc";
import { auth, googleProvider } from "../config/firebase";
import api from "../config/axios";
import { setUser } from "../redux/slices/authSlice";

export default function Login() {
  const dispatch = useDispatch();
  const [signingIn, setSigningIn] = useState(false);
  const [error, setError] = useState("");

  const handleGoogleLogin = async () => {
    try {
      setSigningIn(true);
      setError("");

      // 1. Authenticate with Google popup via Firebase Client SDK
      const result = await signInWithPopup(auth, googleProvider);
      const token = await result.user.getIdToken();

      // 2. Send Firebase JWT to FastAPI Gateway -> Auth Service -> Sets Redis HttpOnly Cookie
      const res = await api.post("/auth/login", { token });

      // 3. Save returned user profile into Redux store
      dispatch(setUser(res.data.user));
    } catch (err) {
      console.error("Login failed:", err);
      setError(err.response?.data?.detail || "Google sign-in failed. Please try again.");
    } finally {
      setSigningIn(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-zinc-950 px-4">
      <div className="w-full max-w-md bg-zinc-900/80 border border-zinc-800 rounded-2xl p-8 shadow-2xl text-center">
        <div className="inline-flex items-center justify-center w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 text-indigo-400 font-bold text-xl mb-4">
          C
        </div>
        <h1 className="text-2xl font-bold text-white tracking-tight">Welcome to Cortex AI</h1>
        <p className="text-zinc-400 text-sm mt-2 mb-8">
          Your multi-agent AI workspace for coding, research, documents, and visuals.
        </p>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-400 text-xs">
            {error}
          </div>
        )}

        <button
          onClick={handleGoogleLogin}
          disabled={signingIn}
          className="w-full flex items-center justify-center gap-3 py-3 px-4 rounded-xl bg-white hover:bg-zinc-100 text-zinc-900 font-medium text-sm transition cursor-pointer disabled:opacity-60"
        >
          <FcGoogle size={20} />
          <span>{signingIn ? "Signing in..." : "Continue with Google"}</span>
        </button>
      </div>
    </div>
  );
}
