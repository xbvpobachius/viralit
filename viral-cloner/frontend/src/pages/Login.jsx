import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { jwtDecode } from "jwt-decode";

export default function Login() {
  const [username, setUser] = useState("");
  const [password, setPass] = useState("");
  const [msg, setMsg] = useState("");
  const navigate = useNavigate();
  const { setUser: setAuthUser } = useAuth();

  const handleLogin = async (e) => {
    e.preventDefault();
    setMsg("Entrando...");
    try {
      let res = await axios.post("http://localhost:8000/auth/login", {
        ig_username: username,
        ig_password: password,
      });
      localStorage.setItem("token", res.data.access_token);

      // Decodifica el token para obtener user info (is_admin, username, etc)
      const payload = jwtDecode(res.data.access_token);
      setAuthUser(payload);

      setMsg("Login correcto 🎉");
      navigate("/dashboard");
    } catch {
      setMsg("Usuario o contraseña incorrectos");
    }
  };

  return (
    <div style={{
      background: "#181924",
      minHeight: "100vh",
      display: "flex",
      alignItems: "center",
      justifyContent: "center"
    }}>
      <form
        onSubmit={handleLogin}
        style={{
          background: "#23243a",
          padding: "2.5rem 2rem",
          borderRadius: "2rem",
          boxShadow: "0 6px 24px #0007",
          display: "flex",
          flexDirection: "column",
          minWidth: "340px",
          maxWidth: "90vw",
          alignItems: "center",
          gap: "1.2rem"
        }}
      >
        <h2 style={{
          color: "#fff",
          marginBottom: "0.5rem",
          fontWeight: "600",
          fontSize: "1.8rem",
          letterSpacing: "1px"
        }}>
          Iniciar Sesión
        </h2>
        <input
          style={inputStyle}
          value={username}
          onChange={e => setUser(e.target.value)}
          placeholder="Usuario"
          required
        />
        <input
          style={inputStyle}
          type="password"
          value={password}
          onChange={e => setPass(e.target.value)}
          placeholder="Contraseña"
          required
        />
        <button
          type="submit"
          style={buttonStyle}
        >
          Entrar
        </button>
        <div style={{
          color: msg.includes("correcto") ? "#42ff93" : "#ff6b80",
          fontWeight: "500",
          minHeight: "22px"
        }}>{msg}</div>
      </form>
    </div>
  );
}

const inputStyle = {
  padding: "0.85rem 1.1rem",
  borderRadius: "1rem",
  border: "none",
  outline: "none",
  fontSize: "1.05rem",
  background: "#2e2f46",
  color: "#fff",
  width: "100%",
  boxShadow: "0 1px 2px #0003"
};
const buttonStyle = {
  padding: "0.95rem 0",
  borderRadius: "1rem",
  background: "linear-gradient(90deg, #5f43ff 20%, #00ffae 100%)",
  border: "none",
  color: "#fff",
  fontWeight: "700",
  fontSize: "1.1rem",
  width: "100%",
  cursor: "pointer",
  marginTop: "0.4rem",
  boxShadow: "0 2px 8px #0005",
  transition: "background 0.2s"
};
