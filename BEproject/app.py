from flask import Flask, render_template_string

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>My Location Map</title>
    <meta charset="utf-8" />

    <!-- Leaflet CSS -->
    <link
      rel="stylesheet"
      href="https://unpkg.com/leaflet/dist/leaflet.css"
    />

    <style>
        body {
            font-family: Arial, sans-serif;
        }
        #map {
            height: 90vh;
            width: 100%;
        }
    </style>
</head>

<body>

<h2>My Current Location (Free Map)</h2>

<div id="map"></div>

<!-- Leaflet JS -->
<script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>

<script>

    // Initialize map (India center by default)
    const map = L.map('map').setView([20, 77], 5);

    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap'
    }).addTo(map);

    // Get user's location
    if (navigator.geolocation) {

        navigator.geolocation.getCurrentPosition(

            function(position) {

                const lat = position.coords.latitude;
                const lon = position.coords.longitude;

                // Zoom to location
                map.setView([lat, lon], 15);

                // Marker
                L.marker([lat, lon])
                    .addTo(map)
                    .bindPopup("You are here!")
                    .openPopup();
            },

            function(error) {
                alert("Location error: " + error.message);
            }

        );

    } else {
        alert("Geolocation not supported.");
    }

</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

if __name__ == "__main__":
    app.run(debug=True)
