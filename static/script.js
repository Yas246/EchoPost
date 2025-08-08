const modeRadios = document.querySelectorAll('input[name="mode"]');
const aiSection = document.getElementById("ai-section");
const generateBtn = document.getElementById("generateBtn");
const ideaInput = document.getElementById("idea");
const twInput = document.getElementById("content-twitter");
oneTwCount = document.getElementById("tw-count");
const liInput = document.getElementById("content-linkedin");
const publishBtn = document.getElementById("publishBtn");
const resultDiv = document.getElementById("result");

function updateTwCounter() {
  const len = (twInput.value || "").length;
  oneTwCount.textContent = len;
  oneTwCount.parentElement.classList.toggle("too-long", len > 280);
}

modeRadios.forEach((r) => {
  r.addEventListener("change", () => {
    aiSection.classList.toggle("hidden", r.value !== "ai" || !r.checked);
  });
});

if (generateBtn) {
  generateBtn.addEventListener("click", async () => {
    const idea = ideaInput.value.trim();
    if (!idea) {
      alert("Veuillez saisir une idée.");
      return;
    }
    generateBtn.disabled = true;
    generateBtn.textContent = "Génération...";
    try {
      const res = await fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ idea }),
      });
      const data = await res.json();
      twInput.value = data.twitter || "";
      liInput.value = data.linkedin || "";
      updateTwCounter();
    } catch (e) {
      alert("Erreur de génération");
    } finally {
      generateBtn.disabled = false;
      generateBtn.textContent = "Générer avec IA";
    }
  });
}

twInput.addEventListener("input", updateTwCounter);
updateTwCounter();

publishBtn.addEventListener("click", async () => {
  const useTwitter = document.getElementById("twitter").checked;
  const useLinkedin = document.getElementById("linkedin").checked;
  const tw = twInput.value.trim();
  const li = liInput.value.trim();
  if (!useTwitter && !useLinkedin) {
    alert("Sélectionnez au moins une plateforme.");
    return;
  }
  if (useTwitter && !tw && useLinkedin && !li) {
    alert("Merci de compléter le contenu.");
    return;
  }

  const form = new FormData();
  form.append("content", "");
  if (useTwitter) form.append("platforms", "twitter");
  if (useLinkedin) form.append("platforms", "linkedin");
  if (useTwitter) form.append("twitter_content", tw);
  if (useLinkedin) form.append("linkedin_content", li);

  const mediaInput = document.getElementById("media");
  for (const file of mediaInput.files) form.append("files", file);

  publishBtn.disabled = true;
  publishBtn.textContent = "Publication...";
  resultDiv.textContent = "";
  try {
    const res = await fetch("/publish", { method: "POST", body: form });
    const data = await res.json();
    resultDiv.textContent = JSON.stringify(data, null, 2);
    resultDiv.classList.remove("pop");
    void resultDiv.offsetWidth; // reflow
    resultDiv.classList.add("pop");
  } catch (e) {
    resultDiv.textContent = "Erreur lors de la publication";
  } finally {
    publishBtn.disabled = false;
    publishBtn.textContent = "Publier";
  }
});
