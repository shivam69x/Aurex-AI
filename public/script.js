const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const send = document.getElementById("send");
const clear = document.getElementById("clear");
const statusText = document.getElementById("status");
const suggestions = document.getElementById("suggestions");
const welcome = document.getElementById("welcome");
const scroller = document.getElementById("scroll");

let history = []; // the conversation, sent to the server for context

// Make text safe first, then support code blocks, inline code, bold, italic and bullets.
function format(text) {
  const safe = text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return safe
    .split(/```/)
    .map((part, i) => {
      if (i % 2) return `<pre><code>${part.replace(/^[\w+#-]*\n/, "").trimEnd()}</code></pre>`;
      return part
        .replace(/^#{1,6} +(.+)$/gm, "<strong>$1</strong>")
        .replace(/^(\s*)[*-] +/gm, "$1• ")
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(?! )([^*\n]+?)(?<! )\*/g, "<em>$1</em>")
        .replace(/`([^`\n]+)`/g, "<code>$1</code>");
    })
    .join("");
}

function addMessage(html, type) {
  const bubble = document.createElement("div");
  bubble.className = `message ${type}`;
  bubble.innerHTML = html;
  messages.append(bubble);
  scroller.scrollTop = scroller.scrollHeight;
  return bubble;
}

function setBusy(busy) {
  send.disabled = busy;
  clear.disabled = busy;
}

async function sendMessage(text) {
  text = text.trim();
  if (!text || send.disabled) return;

  setBusy(true);
  welcome.hidden = true;
  input.value = "";
  resizeInput();
  addMessage(format(text), "user");
  history.push({ role: "user", text });
  const typing = addMessage("<span></span><span></span><span></span>", "bot typing");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ history }),
    });
    if (!response.ok) throw new Error("Server error");
    const data = await response.json();
    history.push({ role: "model", text: data.reply });
    typing.remove();
    addMessage(format(data.reply), "bot");
    const online = data.source === "gemini";
    statusText.className = online ? "online" : "offline";
    statusText.textContent = online ? "Online" : "Offline";
  } catch {
    history.pop();
    typing.remove();
    addMessage("Could not reach the server. Check that app.py is running.", "bot");
  }
  setBusy(false);
  input.focus();
}

// Let the message box grow when the text has more than one line.
function resizeInput() {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight}px`;
}

function startChat() {
  history = [];
  messages.innerHTML = "";
  welcome.hidden = false;
  input.focus();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value);
});
suggestions.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (button) sendMessage(button.dataset.ask);
});
input.addEventListener("input", resizeInput);
// Enter sends the message, Shift + Enter adds a new line.
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    sendMessage(input.value);
  }
});
clear.addEventListener("click", startChat);

startChat();
