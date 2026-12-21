const API_URL = "http://localhost:3000/api";
let currentPage = 1;
const limit = 10;

const tbody = document.getElementById("vuelos-tbody");
const loader = document.getElementById("loader");
const alertBox = document.getElementById("alert-box");
const modal = document.getElementById("modal");
const form = document.getElementById("vuelo-form");

function showAlert(msg, type = "success") {
  alertBox.textContent = msg;
  alertBox.className = `alert alert-${type}`;
  setTimeout(() => alertBox.classList.add("hidden"), 4500);
}

function formatDate(iso) {
  return new Date(iso).toLocaleString("es-EC", {
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit"
  });
}

function toDatetimeLocal(iso) {
  return iso ? iso.slice(0, 16) : "";
}

async function cargarEstadisticas() {
  try {
    const res = await fetch(`${API_URL}/estadisticas`);
    if (!res.ok) return;
    const data = await res.json();
    document.getElementById("stat-total").textContent = data.total;
    document.getElementById("stat-programados").textContent = data.programados;
    document.getElementById("stat-en-vuelo").textContent = data.en_vuelo;
    document.getElementById("stat-aterrizados").textContent = data.aterrizados;
    document.getElementById("stat-cancelados").textContent = data.cancelados;
    document.getElementById("stat-precio").textContent = `$${Number(data.precio_promedio).toFixed(2)}`;
  } catch (err) {
    console.error("Error cargando estadísticas:", err);
  }
}

async function cargarVuelos(page = 1) {
  currentPage = page;
  loader.classList.remove("hidden");
  tbody.innerHTML = "";

  const params = new URLSearchParams({ page, limit });
  const origen = document.getElementById("f-origen").value.trim();
  const destino = document.getElementById("f-destino").value.trim();
  const estado = document.getElementById("f-estado").value;
  const desde = document.getElementById("f-desde").value;
  const hasta = document.getElementById("f-hasta").value;

  if (origen) params.append("origen", origen);
  if (destino) params.append("destino", destino);
  if (estado) params.append("estado", estado);
  if (desde) params.append("fecha_desde", desde);
  if (hasta) params.append("fecha_hasta", hasta);

  try {
    const res = await fetch(`${API_URL}/vuelos?${params.toString()}`);
    if (!res.ok) throw new Error("No se pudieron obtener los vuelos.");
    const { data, pagination } = await res.json();

    if (data.length === 0) {
      tbody.innerHTML = `<tr><td colspan="9" style="text-align:center;">No hay vuelos registrados con esos filtros.</td></tr>`;
    } else {
      tbody.innerHTML = data.map(v => `
        <tr>
          <td><strong>${v.numero_vuelo}</strong></td>
          <td>${v.aerolinea}</td>
          <td>${v.origen} → ${v.destino}</td>
          <td>${formatDate(v.fecha_salida)}</td>
          <td>${formatDate(v.fecha_llegada)}</td>
          <td><span class="badge badge-${v.estado}">${v.estado.replace("_", " ")}</span></td>
          <td>${v.capacidad}</td>
          <td>$${Number(v.precio_base).toFixed(2)}</td>
          <td>
            <button class="btn btn-secondary btn-sm" onclick="editarVuelo(${v.id})">Editar</button>
            <button class="btn btn-danger btn-sm" onclick="eliminarVuelo(${v.id}, '${v.numero_vuelo}')">Eliminar</button>
          </td>
        </tr>
      `).join("");
    }

    document.getElementById("page-info").textContent = `Página ${pagination.page} de ${pagination.total_pages}`;
    document.getElementById("btn-prev").disabled = pagination.page <= 1;
    document.getElementById("btn-next").disabled = pagination.page >= pagination.total_pages;
  } catch (err) {
    showAlert(err.message, "error");
  } finally {
    loader.classList.add("hidden");
  }
}

document.getElementById("btn-nuevo").addEventListener("click", () => {
  form.reset();
  document.getElementById("vuelo-id").value = "";
  document.getElementById("modal-title").textContent = "Registrar Vuelo";
  modal.classList.remove("hidden");
});

document.getElementById("btn-cancelar").addEventListener("click", () => modal.classList.add("hidden"));

document.getElementById("filter-form").addEventListener("submit", (e) => {
  e.preventDefault();
  cargarVuelos(1);
});

document.getElementById("btn-limpiar").addEventListener("click", () => {
  document.getElementById("filter-form").reset();
  cargarVuelos(1);
});

document.getElementById("btn-prev").addEventListener("click", () => cargarVuelos(currentPage - 1));
document.getElementById("btn-next").addEventListener("click", () => cargarVuelos(currentPage + 1));

async function editarVuelo(id) {
  try {
    const res = await fetch(`${API_URL}/vuelos/${id}`);
    if (!res.ok) throw new Error("Vuelo no encontrado.");
    const v = await res.json();
    document.getElementById("vuelo-id").value = v.id;
    document.getElementById("numero_vuelo").value = v.numero_vuelo;
    document.getElementById("aerolinea").value = v.aerolinea;
    document.getElementById("origen").value = v.origen;
    document.getElementById("destino").value = v.destino;
    document.getElementById("fecha_salida").value = toDatetimeLocal(v.fecha_salida);
    document.getElementById("fecha_llegada").value = toDatetimeLocal(v.fecha_llegada);
    document.getElementById("estado").value = v.estado;
    document.getElementById("capacidad").value = v.capacidad;
    document.getElementById("precio_base").value = v.precio_base;
    document.getElementById("modal-title").textContent = `Editar Vuelo ${v.numero_vuelo}`;
    modal.classList.remove("hidden");
  } catch (err) {
    showAlert(err.message, "error");
  }
}

async function eliminarVuelo(id, numero) {
  if (!confirm(`¿Seguro que deseas eliminar el vuelo ${numero}?`)) return;
  try {
    const res = await fetch(`${API_URL}/vuelos/${id}`, { method: "DELETE" });
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || "Error al eliminar.");
    showAlert(`Vuelo ${numero} eliminado correctamente.`);
    await Promise.all([cargarVuelos(currentPage), cargarEstadisticas()]);
  } catch (err) {
    showAlert(err.message, "error");
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("vuelo-id").value;
  const payload = {
    numero_vuelo: document.getElementById("numero_vuelo").value.trim().toUpperCase(),
    aerolinea: document.getElementById("aerolinea").value.trim(),
    origen: document.getElementById("origen").value.trim().toUpperCase(),
    destino: document.getElementById("destino").value.trim().toUpperCase(),
    fecha_salida: document.getElementById("fecha_salida").value,
    fecha_llegada: document.getElementById("fecha_llegada").value,
    estado: document.getElementById("estado").value,
    capacidad: parseInt(document.getElementById("capacidad").value, 10),
    precio_base: parseFloat(document.getElementById("precio_base").value),
  };

  // Validación en cliente
  if (!/^[A-Z]{2}\d{4}$/.test(payload.numero_vuelo)) {
    return showAlert("El número de vuelo debe tener formato AA1234.", "error");
  }
  if (!/^[A-Z]{3}$/.test(payload.origen) || !/^[A-Z]{3}$/.test(payload.destino)) {
    return showAlert("Los códigos IATA deben tener exactamente 3 letras.", "error");
  }
  if (payload.origen === payload.destino) {
    return showAlert("El destino debe ser distinto al origen.", "error");
  }
  if (new Date(payload.fecha_llegada) <= new Date(payload.fecha_salida)) {
    return showAlert("La fecha de llegada debe ser posterior a la fecha de salida.", "error");
  }

  try {
    const url = id ? `${API_URL}/vuelos/${id}` : `${API_URL}/vuelos`;
    const method = id ? "PUT" : "POST";
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      const msg = data.details ? data.details.join(" | ") : (data.message || "Error al guardar.");
      throw new Error(msg);
    }
    modal.classList.add("hidden");
    showAlert(id ? "Vuelo actualizado correctamente." : "Vuelo registrado correctamente.");
    await Promise.all([cargarVuelos(1), cargarEstadisticas()]);
  } catch (err) {
    showAlert(err.message, "error");
  }
});

// Inicializar
cargarVuelos(1);
cargarEstadisticas();