const $ = (id) => document.getElementById(id);
const latInput = $("latitude"), lonInput = $("longitude");
const initial = [Number(latInput.value), Number(lonInput.value)];
const map = L.map("map").setView(initial, 10);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19, attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);
let marker = L.marker(initial, {draggable:true}).addTo(map);
function updatePin(lat, lon) {
  marker.setLatLng([lat, lon]);
  latInput.value = lat.toFixed(6);
  lonInput.value = lon.toFixed(6);
}
map.on("click", e => updatePin(e.latlng.lat, e.latlng.lng));
marker.on("dragend", e => {
  const p = e.target.getLatLng();
  updatePin(p.lat, p.lng);
});
function number(id) { return Number($(id).value); }

$("predictionForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("error").textContent = "";
  const btn = document.querySelector(".analyze-btn");
  btn.disabled = true;
  btn.querySelector("span").textContent = "Analysing...";
  const payload = {
    village: $("village").value.trim(),
    latitude: number("latitude"), longitude: number("longitude"),
    rainfall: number("rainfall"), soil: $("soil").value,
    geology: $("geology").value,
    working_borewells: number("working_borewells"),
    failed_borewells: number("failed_borewells"),
    nearby_water_sources: number("nearby_water_sources")
  };
  try {
    const response = await fetch("/api/predict", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Could not analyse this location.");
    $("score").textContent = result.score;
    $("meterFill").style.width = result.score + "%";
    $("potential").textContent = result.potential + " potential";
    $("potentialText").textContent = result.potential;
    $("risk").textContent = result.shortage_risk;
    $("advice").textContent = result.advice;
    $("disclaimer").textContent = result.disclaimer;
    $("results").classList.remove("hidden");
    $("results").scrollIntoView({behavior:"smooth", block:"start"});
  } catch (err) {
    $("error").textContent = err.message;
  } finally {
    btn.disabled = false;
    btn.querySelector("span").textContent = "Analyse groundwater potential";
  }
});
