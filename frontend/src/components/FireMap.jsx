import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";

function riskColor(level) {
  if (level === "HIGH") {
    return "#c92a2a";
  }
  if (level === "MEDIUM") {
    return "#f08c00";
  }
  return "#2b8a3e";
}

export default function FireMap({ hotspots }) {
  return (
    <MapContainer
      center={[-25.2744, 133.7751]}
      zoom={4}
      style={{ height: "280px", borderRadius: "12px" }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {hotspots.map((spot) => (
        <CircleMarker
          key={`${spot.region}-${spot.lat}-${spot.lng}`}
          center={[spot.lat, spot.lng]}
          radius={10}
          pathOptions={{ color: riskColor(spot.risk) }}
        >
          <Popup>
            <strong>{spot.region}</strong>
            <br />
            Risk: {spot.risk}
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
