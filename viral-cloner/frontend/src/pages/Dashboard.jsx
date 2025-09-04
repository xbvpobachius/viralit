import React, { useEffect, useState } from "react";
import axios from "axios";

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    axios
      .get("http://localhost:8000/stats/summary?user_id=1", {
        headers: { Authorization: `Bearer ${token}` },
      })
      .then((res) => setStats(res.data));
  }, []);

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
        minWidth: "340px",
        maxWidth: "90vw",
        alignItems: "center",
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        gap: "1.1rem"
      }}>
        <h2 style={{
          color: "#fff",
          marginBottom: "0.5rem",
          fontWeight: "600",
          fontSize: "1.8rem",
          letterSpacing: "1px"
        }}>
          Dashboard
        </h2>
        {!stats ? (
          <p>Cargando estadísticas...</p>
        ) : (
          <>
            <div style={{
              background: "#242747",
              borderRadius: "1rem",
              padding: "1.2rem",
              width: "100%",
              textAlign: "center",
              fontSize: "1.15rem",
              marginBottom: "1rem"
            }}>
              <div>
                <strong>Vídeos totales:</strong> {stats.total_videos}
              </div>
              <div>
                <strong>Vídeos publicados:</strong> {stats.published_videos}
              </div>
            </div>
            <div style={{
              color: "#aaa",
              fontSize: "0.97rem",
              marginTop: "0.6rem",
              textAlign: "center"
            }}>
              Desde aquí verás todas tus estadísticas globales.<br />
              Navega con el menú superior para gestionar tu calendario y más.
            </div>
          </>
        )}
      </div>
    </div>
  );
}
