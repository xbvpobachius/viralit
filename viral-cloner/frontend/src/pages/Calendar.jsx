// src/pages/Calendar.jsx
import React, { useEffect, useState } from "react";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/daygrid";
import { FaSyncAlt } from "react-icons/fa";
import axios from "axios";

export default function Calendar() {
  const [videos, setVideos] = useState([]);
  const [status, setStatus] = useState("Pendiente");
  const [loading, setLoading] = useState(false);
  const [modalVideo, setModalVideo] = useState(null);

  // Fetch videos
  const fetchVideos = async () => {
    setLoading(true);
    const token = localStorage.getItem("token");
    try {
      const res = await axios.get("http://localhost:8000/videos/", {
        headers: { Authorization: `Bearer ${token}` },
      });
      setVideos(res.data);
    } catch (e) {
      setVideos([]);
    }
    setLoading(false);
  };

  useEffect(() => { fetchVideos(); }, []);

  // Formatea reels a eventos de FullCalendar
  const events = videos
    .filter((v) => (status === "Pendiente" ? !v.published : v.published))
    .map((v) => ({
      title: v.filename,
      date: v.scheduled_time,
      backgroundColor: v.published ? "#42ff93" : "#23243a",
      borderColor: v.published ? "#42ff93" : "#ff6b80",
      textColor: "#fff",
      extendedProps: v,
    }));

  return (
    <div style={styles.bg}>
      <div style={styles.card}>
        <div style={styles.header}>
          <h2 style={styles.title}>Calendario de publicaciones</h2>
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <button onClick={fetchVideos} style={styles.reloadBtn} disabled={loading}>
              <FaSyncAlt size={22} />
            </button>
            <select value={status} onChange={e => setStatus(e.target.value)} style={styles.select}>
              <option>Pendiente</option>
              <option>Publicado</option>
            </select>
          </div>
        </div>
        <FullCalendar
          plugins={[dayGridPlugin]}
          initialView="dayGridMonth"
          height="auto"
          events={events}
          eventContent={(eventInfo) => renderEventContent(eventInfo, setModalVideo)}
          headerToolbar={{
            left: "prev today next",
            center: "title",
            right: "dayGridMonth,dayGridWeek",
          }}
          locale="es"
          fixedWeekCount={false}
          dayMaxEvents={3}
        />
        {modalVideo && (
          <VideoModal video={modalVideo} onClose={() => setModalVideo(null)} />
        )}
      </div>
      <CalendarProStyles />
    </div>
  );
}

// Modal para ver el vídeo (más pequeño y con "X" grande)
function VideoModal({ video, onClose }) {
  const videoUrl = `http://localhost:8000/media/${video.filename}`;
  return (
    <div style={modalStyles.overlay} onClick={onClose}>
      <div
        style={modalStyles.modal}
        onClick={e => e.stopPropagation()} // No cerrar al hacer click dentro del modal
      >
        <button style={modalStyles.closeBtn} onClick={onClose}>×</button>
        <h3 style={{
          color: "#fff", margin: "0 0 16px 0",
          fontWeight: 600, fontSize: "1.12rem", textAlign: "center"
        }}>{video.filename}</h3>
        <video
          src={videoUrl}
          controls
          style={{
            maxWidth: "350px",
            maxHeight: "48vh",
            width: "100%",
            borderRadius: "1rem",
            background: "#181924",
            display: "block",
            margin: "0 auto"
          }}
        />
      </div>
    </div>
  );
}

// Evento personalizado: icono de estado y el nombre del vídeo clickeable
function renderEventContent(eventInfo, setModalVideo) {
  return (
    <div className="custom-event">
      <span className="event-dot" style={{
        background: eventInfo.event.extendedProps.published ? "#42ff93" : "#ff6b80"
      }} />
      <span
        style={{ cursor: "pointer", textDecoration: "underline", color: "#5f43ff" }}
        onClick={e => {
          e.stopPropagation();
          setModalVideo(eventInfo.event.extendedProps);
        }}
      >
        {eventInfo.event.title}
      </span>
    </div>
  );
}

// Estilos avanzados para FullCalendar (sobrescribe sus clases internas)
function CalendarProStyles() {
  return (
    <style>
      {`
      .fc, .fc-media-screen { background: transparent; }
      .fc .fc-toolbar-title {
        color: #fff !important;
        font-size: 2.2rem !important;
        font-weight: 800;
        letter-spacing: 1.1px;
        text-shadow: 0 3px 16px #0005;
      }
      .fc .fc-daygrid-event {
        max-width: 97% !important;
        margin: 2.5px auto !important;
        border-radius: 10px !important;
        padding: 2px 12px 2px 7px !important;
        box-sizing: border-box;
        border-width: 2.2px !important;
        font-size: 1rem;
        display: flex;
        align-items: center;
        gap: 6px;
        background: linear-gradient(90deg, #181924 60%, #ff6b80 120%);
        overflow: hidden;
        white-space: nowrap;
        text-overflow: ellipsis;
        font-weight: 600;
      }
      .fc .fc-daygrid-event-dot {
        display: none;
      }
      .custom-event {
        display: flex; align-items: center; gap: 7px;
      }
      .custom-event .event-dot {
        display: inline-block;
        width: 10px; height: 10px; border-radius: 50%;
        margin-right: 2px;
        border: 1.6px solid #fff4;
      }
      .fc .fc-daygrid-day-frame { padding: 4px 2px !important; }
      .fc .fc-toolbar.fc-header-toolbar {
        margin-bottom: 1.4rem !important;
      }
      .fc .fc-button {
        background: #242747 !important;
        border-radius: 8px !important;
        color: #fff !important;
        border: none !important;
        box-shadow: 0 1px 6px #0002;
        margin: 0 3px;
        font-weight: 700;
        transition: background 0.12s;
      }
      .fc .fc-button:hover, .fc .fc-button.fc-button-active {
        background: linear-gradient(90deg, #5f43ff 20%, #00ffae 100%) !important;
        color: #fff !important;
      }
      .fc .fc-daygrid-day-number {
        color: #b8bbee;
        font-weight: 700;
        font-size: 1.04rem;
        margin-bottom: 2px;
      }
      .fc .fc-col-header-cell-cushion { color: #fff !important; font-weight: 600; font-size: 1.12rem; }
      `}
    </style>
  );
}

const styles = {
  bg: {
    background: "#181924",
    minHeight: "100vh",
    width: "100vw",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
  },
  card: {
    background: "#23243a",
    padding: "2.5rem 2rem",
    borderRadius: "2rem",
    boxShadow: "0 8px 32px #0008",
    minWidth: "900px",
    maxWidth: "1200px",
    width: "80vw",
    alignItems: "center",
    color: "#fff",
    display: "flex",
    flexDirection: "column",
    gap: "1.5rem"
  },
  header: {
    width: "100%",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: "1.3rem",
  },
  title: {
    color: "#fff",
    fontWeight: "800",
    fontSize: "2.2rem",
    letterSpacing: "1.2px"
  },
  reloadBtn: {
    border: "none",
    background: "linear-gradient(90deg, #5f43ff 10%, #00ffae 90%)",
    color: "#fff",
    padding: "0.55rem 0.8rem",
    borderRadius: "50%",
    marginRight: "0.9rem",
    cursor: "pointer",
    boxShadow: "0 2px 8px #0005",
    fontSize: "1.05rem",
    transition: "background 0.13s"
  },
  select: {
    padding: "0.7rem 1.2rem",
    borderRadius: "1rem",
    border: "none",
    background: "#242747",
    color: "#fff",
    fontWeight: 700,
    fontSize: "1.07rem",
    boxShadow: "0 2px 8px #0002"
  }
};

const modalStyles = {
  overlay: {
    position: "fixed",
    top: 0, left: 0, right: 0, bottom: 0,
    background: "rgba(0,0,0,0.67)",
    zIndex: 10000,
    display: "flex",
    alignItems: "center",
    justifyContent: "center"
  },
  modal: {
    background: "#23243a",
    padding: "2.1rem 1.2rem 1.5rem 1.2rem",
    borderRadius: "1.25rem",
    boxShadow: "0 4px 32px #000a",
    minWidth: 260,
    maxWidth: 370,
    width: "94vw",
    position: "relative",
    display: "flex",
    flexDirection: "column",
    alignItems: "center"
  },
  closeBtn: {
    position: "absolute",
    top: 10,
    right: 14,
    fontSize: "2.1rem",
    background: "none",
    border: "none",
    color: "#ff6b80",
    fontWeight: 900,
    cursor: "pointer",
    zIndex: 10,
    lineHeight: 1,
    transition: "color 0.2s"
  }
};

