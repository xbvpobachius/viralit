import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <nav
      style={{
        background: "#23243a",
        padding: "16px 40px",
        display: "flex",
        alignItems: "center",
        width: "100%",
        minHeight: "58px",
        boxShadow: "0 2px 12px #0003",
      }}
    >
      <div style={{
        display: "flex",
        alignItems: "center",
        gap: "30px",
        width: "100%",
      }}>
        {/* Marca a la izquierda */}
        <div style={{
          fontWeight: 800,
          fontSize: "1.33rem",
          color: "#5f43ff",
          letterSpacing: "2px"
        }}>
          VIRALIT
        </div>

        {/* Enlaces - condicional */}
        {!user ? (
          <>
            <Link style={navLink} to="/login">Login</Link>
            <Link style={navLink} to="/register">Registro</Link>
          </>
        ) : (
          <>
            <Link style={navLink} to="/dashboard">Dashboard</Link>
            <Link style={navLink} to="/calendar">Calendario</Link>
            <span style={{
              color: "#42ff93",
              fontWeight: 600,
              marginLeft: 12,
              marginRight: 4
            }}>
              {user.ig_username}
            </span>
            <button
              onClick={() => {
                logout();
                navigate("/login");
              }}
              style={{
                ...navLink,
                background: "none",
                border: "none",
                cursor: "pointer",
                color: "#ff6b80"
              }}
            >
              Cerrar sesión
            </button>
          </>
        )}
      </div>
    </nav>
  );
}

const navLink = {
  color: "#fff",
  textDecoration: "none",
  fontWeight: 500,
  fontSize: "1.05rem",
  transition: "color 0.15s",
  padding: "4px 10px",
  borderRadius: "7px",
  letterSpacing: "0.5px"
};
