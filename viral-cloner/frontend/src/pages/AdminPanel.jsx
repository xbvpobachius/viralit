import React, { useEffect, useState } from "react";
import axios from "axios";

export default function AdminPanel() {
  const [users, setUsers] = useState([]);
  const token = localStorage.getItem("token");

  useEffect(() => {
    axios
      .get("http://localhost:8000/admin/users", {
        headers: { Authorization: `Bearer ${token}` }
      })
      .then(res => setUsers(res.data))
      .catch(err => alert("No autorizado o error cargando usuarios."));
  }, [token]);

  return (
    <div style={{
      background: "#181924",
      minHeight: "100vh",
      display: "flex",
      alignItems: "center",
      justifyContent: "center"
    }}>
      <div style={{
        background: "#23243a",
        padding: "2.5rem 2rem",
        borderRadius: "2rem",
        boxShadow: "0 6px 24px #0007",
        minWidth: "380px",
        maxWidth: "95vw",
        color: "#fff"
      }}>
        <h2 style={{ fontSize: "1.6rem", fontWeight: "700", marginBottom: "1.4rem" }}>
          Panel de Administración
        </h2>
        <table style={{
          width: "100%",
          borderCollapse: "collapse",
          background: "transparent"
        }}>
          <thead>
            <tr>
              <th style={thStyle}>ID</th>
              <th style={thStyle}>IG Usuario</th>
              <th style={thStyle}>Cuenta Clon</th>
              <th style={thStyle}>Es Admin</th>
            </tr>
          </thead>
          <tbody>
            {users.map(u => (
              <tr key={u.id}>
                <td style={tdStyle}>{u.id}</td>
                <td style={tdStyle}>{u.ig_username}</td>
                <td style={tdStyle}>{u.target_account}</td>
                <td style={tdStyle}>{u.is_admin ? "Sí" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

const thStyle = {
  borderBottom: "2px solid #444",
  padding: "0.6rem",
  textAlign: "left"
};
const tdStyle = {
  borderBottom: "1px solid #333",
  padding: "0.55rem"
};
