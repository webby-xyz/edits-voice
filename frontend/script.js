const API_URL = "YOUR_BACKEND_URL";

const fileInput =
  document.getElementById("fileInput");

const dropZone =
  document.getElementById("dropZone");

const chooseBtn =
  document.getElementById("chooseBtn");

const fileBox =
  document.getElementById("fileBox");

const fileName =
  document.getElementById("fileName");

const fileSize =
  document.getElementById("fileSize");

const removeBtn =
  document.getElementById("removeBtn");

const processBtn =
  document.getElementById("processBtn");

const processing =
  document.getElementById("processing");

const result =
  document.getElementById("result");

const audioPlayer =
  document.getElementById("audioPlayer");

const downloadBtn =
  document.getElementById("downloadBtn");


let selectedFile = null;


chooseBtn.addEventListener(
  "click",
  function(event) {

    event.stopPropagation();

    fileInput.click();

  }
);


dropZone.addEventListener(
  "click",
  function() {

    fileInput.click();

  }
);


fileInput.addEventListener(
  "change",
  function() {

    if (this.files.length) {

      selectFile(this.files[0]);

    }

  }
);


dropZone.addEventListener(
  "dragover",
  function(event) {

    event.preventDefault();

    dropZone.classList.add("drag");

  }
);


dropZone.addEventListener(
  "dragleave",
  function() {

    dropZone.classList.remove("drag");

  }
);


dropZone.addEventListener(
  "drop",
  function(event) {

    event.preventDefault();

    dropZone.classList.remove("drag");

    const file =
      event.dataTransfer.files[0];

    if (file) {

      selectFile(file);

    }

  }
);


function selectFile(file) {

  if (!file.type.startsWith("audio/")) {

    alert("Please select an audio file.");

    return;

  }

  selectedFile = file;

  fileName.textContent =
    file.name;

  fileSize.textContent =
    formatSize(file.size);

  fileBox.hidden = false;

  processBtn.disabled = false;

  result.hidden = true;

}


function formatSize(bytes) {

  if (bytes < 1024 * 1024) {

    return (
      (bytes / 1024).toFixed(1)
      + " KB"
    );

  }

  return (
    (bytes / 1024 / 1024).toFixed(2)
    + " MB"
  );

}


removeBtn.addEventListener(
  "click",
  function() {

    selectedFile = null;

    fileInput.value = "";

    fileBox.hidden = true;

    processBtn.disabled = true;

    result.hidden = true;

  }
);


processBtn.addEventListener(
  "click",
  async function() {

    if (!selectedFile) {

      alert("Please select a song.");

      return;

    }


    if (
      API_URL ===
      "YOUR_BACKEND_URL"
    ) {

      alert(
        "First add your deployed backend URL in script.js"
      );

      return;

    }


    const formData =
      new FormData();

    formData.append(
      "file",
      selectedFile
    );


    processBtn.disabled = true;

    processing.hidden = false;

    result.hidden = true;


    try {

      const response =
        await fetch(
          API_URL +
          "/api/remove-vocals",
          {
            method: "POST",
            body: formData
          }
        );


      const data =
        await response.json();


      if (!response.ok) {

        throw new Error(
          data.detail ||
          "AI processing failed."
        );

      }


      const audioURL =
        API_URL +
        data.download_url;


      audioPlayer.src =
        audioURL;


      downloadBtn.href =
        audioURL;


      downloadBtn.download =
        data.filename ||
        "instrumental.mp3";


      processing.hidden = true;

      result.hidden = false;


    } catch (error) {

      processing.hidden = true;

      alert(
        "Error: " +
        error.message
      );

    } finally {

      processBtn.disabled = false;

    }

  }
);
