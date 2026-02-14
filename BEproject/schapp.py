from flask import Flask, request, jsonify
from docx import Document
import os

app = Flask(__name__)


# ----------------------------
# Extract Values from DOCX
# ----------------------------
def extract_soil_values(docx_path):

    doc = Document(docx_path)

    results = {
        "pH": None,
        "N": None,
        "P": None,
        "K": None
    }

    keywords = {
        "pH": ["pH"],
        "N": ["नाइट्रोजन", "(N)"],
        "P": ["फास्फोरस", "(P)"],
        "K": ["पोटैशियम", "(K)"]
    }

    for table in doc.tables:

        for row in table.rows:

            cells = [cell.text.strip() for cell in row.cells]

            for i, cell in enumerate(cells):

                for key, words in keywords.items():

                    if any(word in cell for word in words):

                        if i + 1 < len(cells):

                            value = cells[i + 1].replace("\n", "").strip()

                            if value.replace(".", "").isdigit():

                                results[key] = float(value)

    return results


# ----------------------------
# Frontend (HTML in Python)
# ----------------------------
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>

<title>Soil Health Card Upload</title>

<style>

body {
    font-family: Arial;
    background: #f4f6f9;
    text-align: center;
    padding: 40px;
}

.box {
    width: 400px;
    height: 200px;
    border: 2px dashed #4CAF50;
    margin: auto;
    background: white;
    padding: 30px;
    cursor: pointer;
}

.box:hover {
    background: #f1fff1;
}

#result {
    margin-top: 25px;
    font-size: 18px;
}

</style>

</head>


<body>

<h2>Upload Soil Health Card</h2>

<div class="box" id="box">
    Drag & Drop DOCX Here<br><br>
    OR Click
    <input type="file" id="file" hidden>
</div>

<div id="result"></div>


<script>

const box = document.getElementById("box");
const fileInput = document.getElementById("file");
const result = document.getElementById("result");


box.onclick = () => fileInput.click();


box.ondragover = e => {
    e.preventDefault();
    box.style.borderColor = "blue";
};


box.ondragleave = () => {
    box.style.borderColor = "#4CAF50";
};


box.ondrop = e => {

    e.preventDefault();
    box.style.borderColor = "#4CAF50";

    upload(e.dataTransfer.files[0]);
};


fileInput.onchange = () => upload(fileInput.files[0]);


function upload(file){

    if(!file.name.endsWith(".docx")){
        alert("Upload DOCX file only!");
        return;
    }

    let data = new FormData();
    data.append("file", file);


    fetch("/upload", {
        method: "POST",
        body: data
    })

    .then(r => r.json())

    .then(d => {

        result.innerHTML = `
            <h3>Extracted Values</h3>
            <p>pH : ${d.pH}</p>
            <p>N  : ${d.N}</p>
            <p>P  : ${d.P}</p>
            <p>K  : ${d.K}</p>
        `;
    });

}

</script>

</body>
</html>
"""


# ----------------------------
# Routes
# ----------------------------
@app.route("/")
def home():
    return HTML_PAGE


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["file"]

    temp_path = "temp.docx"
    file.save(temp_path)

    data = extract_soil_values(temp_path)

    os.remove(temp_path)

    return jsonify(data)


# ----------------------------
# Run App
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)
