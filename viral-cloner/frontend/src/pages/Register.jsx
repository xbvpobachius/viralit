import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function Register() {
  const [cuentaIG, setCuentaIG] = useState("");
  const [pwIG, setPwIG] = useState("");
  const [cuentaClonar, setCuentaClonar] = useState("");
  const [videosDia, setVideosDia] = useState(3);
  const [tipoClonacion, setTipoClonacion] = useState("parcial");
  const [msg, setMsg] = useState("");
  const navigate = useNavigate();

  const handleRegister = async (e) => {
    e.preventDefault();

    const data = {
      ig_username: cuentaIG,
      ig_password: pwIG,
      target_account: cuentaClonar,
      videos_por_dia: videosDia,
      tipo_clonacion: tipoClonacion
    };

    try {
      await axios.post("http://localhost:8000/accounts/create", data);
      setMsg("¡Cuenta creada correctamente! Inicia sesión.");
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      setMsg("Error al crear cuenta. ¿Ya existe?");
    }
  };

  return (
    <div style={styles.wrapper}>
      <form onSubmit={handleRegister} style={styles.form}>
        <h2 style={styles.title}>CREAR CUENTA</h2>
        <input
          style={styles.input}
          value={cuentaIG}
          onChange={e => setCuentaIG(e.target.value)}
          placeholder="Cuenta IG"
          required
        />
        <input
          style={styles.input}
          type="password"
          value={pwIG}
          onChange={e => setPwIG(e.target.value)}
          placeholder="Contraseña IG"
          required
        />
        <input
          style={styles.input}
          value={cuentaClonar}
          onChange={e => setCuentaClonar(e.target.value)}
          placeholder="Cuenta a clonar"
          required
        />
        <div style={{ width: "100%" }}>
          <label style={styles.label}>Vídeos al día</label>
          <div style={styles.radioGroup}>
            {[1, 2, 3].map(n => (
              <label key={n} style={styles.radioLabel}>
                <input
                  type="radio"
                  name="videosDia"
                  value={n}
                  checked={videosDia === n}
                  onChange={() => setVideosDia(n)}
                  style={styles.radio}
                />{" "}
                {n}
              </label>
            ))}
          </div>
        </div>
        <div style={{ width: "100%", marginBottom: 8 }}>
          <label style={styles.label}>Tipo de clonación</label>
          <select
            value={tipoClonacion}
            onChange={e => setTipoClonacion(e.target.value)}
            style={styles.select}
          >
            <option value="parcial">Parcial (10 vídeos)</option>
            <option value="media">Media (50 vídeos)</option>
            <option value="total">Total (todos)</option>
          </select>
        </div>
        <button type="submit" style={styles.button}>
          VIRALIT
        </button>
        {msg && (
          <div style={{
            marginTop: 12,
            color: msg.startsWith("¡Cuenta creada") ? "#42ff93" : "#ff6b80",
            fontWeight: 600,
            fontSize: "1.08rem",
            textAlign: "center"
          }}>
            {msg}
          </div>
        )}
      </form>
    </div>
  );
}

const styles = {
  wrapper: {
    background: "#181924",
    minHeight: "100vh",
    display: "flex",
    alignItems: "center",
    justifyContent: "center"
  },
  form: {
    background: "#23243a",
    padding: "2.5rem 2rem",
    borderRadius: "2rem",
    boxShadow: "0 6px 24px #0007",
    display: "flex",
    flexDirection: "column",
    minWidth: "350px",
    maxWidth: "95vw",
    alignItems: "center",
    gap: "1.1rem"
  },
  title: {
    color: "#fff",
    marginBottom: "0.5rem",
    fontWeight: "600",
    fontSize: "1.7rem",
    letterSpacing: "1px"
  },
  input: {
    padding: "0.85rem 1.1rem",
    borderRadius: "1rem",
    border: "none",
    outline: "none",
    fontSize: "1.05rem",
    background: "#2e2f46",
    color: "#fff",
    width: "100%",
    boxShadow: "0 1px 2px #0003",
    marginBottom: "0.2rem"
  },
  label: {
    color: "#fff",
    fontWeight: 500,
    marginBottom: 4
  },
  radioGroup: {
    display: "flex",
    gap: "1rem",
    marginTop: 4
  },
  radioLabel: {
    color: "#fff",
    fontWeight: 400
  },
  radio: {
    accentColor: "#5f43ff",
    marginRight: 6
  },
  select: {
    padding: "0.7rem 1rem",
    borderRadius: "1rem",
    border: "none",
    background: "#2e2f46",
    color: "#fff",
    fontSize: "1.05rem",
    width: "100%",
    marginTop: "0.2rem"
  },
  button: {
    padding: "0.95rem 0",
    borderRadius: "1rem",
    background: "linear-gradient(90deg, #5f43ff 20%, #00ffae 100%)",
    border: "none",
    color: "#fff",
    fontWeight: "700",
    fontSize: "1.1rem",
    width: "100%",
    cursor: "pointer",
    marginTop: "1rem",
    boxShadow: "0 2px 8px #0005",
    letterSpacing: "2px",
    textTransform: "uppercase"
  }
};
