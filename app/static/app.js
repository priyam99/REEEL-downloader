const form = document.getElementById("download-form");
const urlInput = document.getElementById("reel-url");
const loader = document.getElementById("loader");
const message = document.getElementById("message");
const downloadLink = document.getElementById("download-link");
const submitBtn = document.getElementById("submit-btn");

function setLoading(isLoading) {
  loader.classList.toggle("hidden", !isLoading);
  submitBtn.disabled = isLoading;
}

function setMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  downloadLink.classList.add("hidden");
  setMessage("");
  setLoading(true);

  try {
    const response = await fetch("/download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: urlInput.value }),
    });
    const data = await response.json();

    if (!response.ok) {
      setMessage(data.detail || "Failed to process reel.", true);
      return;
    }

    setMessage("Reel processed. Click below to download.");
    downloadLink.href = data.download_url;
    downloadLink.textContent = `Download ${data.file_name}`;
    downloadLink.classList.remove("hidden");
  } catch (err) {
    setMessage("Network error. Please try again.", true);
  } finally {
    setLoading(false);
  }
});
