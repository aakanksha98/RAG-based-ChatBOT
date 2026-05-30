const fileInput = document.querySelector("#fileInput");
const uploadButton = document.querySelector("#uploadButton");
const notice = document.querySelector("#notice");
const statusText = document.querySelector("#statusText");
const chatMessages = document.querySelector("#chatMessages");
const chatForm = document.querySelector("#chatForm");
const questionInput = document.querySelector("#questionInput");
const sendButton = document.querySelector("#sendButton");

let busy = false;

checkHealth();

uploadButton.addEventListener("click", () => {
  if (!busy) {
    fileInput.click();
  }
});

fileInput.addEventListener("change", async () => {
  const file = fileInput.files[0];
  if (!file) {
    return;
  }

  await uploadDocument(file);
  fileInput.value = "";
});

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question || busy) {
    return;
  }

  questionInput.value = "";
  appendMessage("user", question);
  await askQuestion(question);
});

async function checkHealth() {
  try {
    const response = await fetch("/api/health");
    if (!response.ok) {
      throw new Error("Backend unavailable");
    }
    statusText.textContent = "Backend connected";
  } catch {
    statusText.textContent = "Backend is not reachable";
  }
}

async function uploadDocument(file) {
  setBusy(true);
  showNotice(`Uploading and indexing ${file.name}...`, "success");

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Upload failed.");
    }

    showNotice(
      `${data.file_name} indexed successfully. ${data.chunks_created} chunks created.`,
      "success"
    );
  } catch (error) {
    showNotice(error.message || "Upload failed while indexing the document.", "error");
  } finally {
    setBusy(false);
  }
}

async function askQuestion(question) {
  setBusy(true);
  const loadingMessage = appendMessage("assistant", "Thinking with the uploaded document...");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Chat failed.");
    }

    loadingMessage.remove();
    appendMessage("assistant", data.answer, data.sources);
  } catch (error) {
    loadingMessage.remove();
    appendMessage("assistant", error.message || "Chat failed while generating an answer.");
  } finally {
    setBusy(false);
  }
}

function appendMessage(role, text, sources = []) {
  const article = document.createElement("article");
  article.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  if (sources.length > 0) {
    bubble.appendChild(renderSources(sources));
  }

  article.appendChild(bubble);
  chatMessages.appendChild(article);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return article;
}

function renderSources(sources) {
  const wrapper = document.createElement("section");
  wrapper.className = "sources";

  const heading = document.createElement("h2");
  heading.textContent = "Sources";
  wrapper.appendChild(heading);

  const list = document.createElement("ul");
  for (const source of sources) {
    const item = document.createElement("li");
    const page = source.page ? `, page ${source.page}` : "";
    item.textContent = `${source.file_name}${page}: ${source.text_preview}`;
    list.appendChild(item);
  }
  wrapper.appendChild(list);

  return wrapper;
}

function showNotice(message, type) {
  notice.textContent = message;
  notice.className = `notice ${type}`;
  notice.hidden = false;
}

function setBusy(nextBusy) {
  busy = nextBusy;
  uploadButton.disabled = busy;
  sendButton.disabled = busy;
  questionInput.disabled = busy;
}
