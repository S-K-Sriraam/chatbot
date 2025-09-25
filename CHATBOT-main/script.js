// script.js — frontend logic

const messagesEl = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("input");

// Keep track of conversation
let conversation = [];

// Utility to render a message bubble
function addMessage(role, text) {
  const el = document.createElement("div");
  el.className = `message ${role === "user" ? "user" : "bot"}`;
  el.textContent = text;
  messagesEl.appendChild(el);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

// Handle form submission
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const text = input.value.trim();
  if (!text) return;

  // Show user message
  addMessage("user", text);
  conversation.push({ role: "user", content: text });
  input.value = "";

  // Temporary "typing…" placeholder
  const loadingEl = document.createElement("div");
  loadingEl.className = "message bot";
  loadingEl.textContent = "...";
  messagesEl.appendChild(loadingEl);
  messagesEl.scrollTop = messagesEl.scrollHeight;

  try {
    // Call backend API
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: conversation }),
    });

    const data = await res.json();
    messagesEl.removeChild(loadingEl);

    if (data.error) {
      addMessage("bot", `Error: ${data.error}`);
      console.error(data.error);
      return;
    }

    const reply = data.reply || "";
    addMessage("bot", reply);
    conversation.push({ role: "model", content: reply });
  } catch (err) {
    messagesEl.removeChild(loadingEl);
    addMessage("bot", "Network error — check server logs");
    console.error("Fetch error:", err);
  }
});
