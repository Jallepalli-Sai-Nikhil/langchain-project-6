const ordersListEl = document.getElementById("orders-list");
const selectedOrderInfoEl = document.getElementById("selected-order-info");
const orderDetailsEl = document.getElementById("order-details");
const chatMessagesEl = document.getElementById("chat-messages");
const chatFormEl = document.getElementById("chat-form");
const messageInputEl = document.getElementById("message-input");
const sendBtnEl = document.getElementById("send-btn");
const clearChatBtnEl = document.getElementById("clear-chat-btn");

const sessionId =
  window.crypto && crypto.randomUUID
    ? crypto.randomUUID()
    : `session-${Date.now()}`;

let selectedOrder = null;

function appendMessage(role, text, needsHumanSupport = false) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  div.textContent = text;

  if (needsHumanSupport) {
    const badge = document.createElement("div");
    badge.className = "handoff-badge";
    badge.textContent = "Human support recommended";
    div.appendChild(badge);
  }

  chatMessagesEl.appendChild(div);
  chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
}

function renderOrderDetails(order) {
  selectedOrderInfoEl.innerHTML = "";
  const title = document.createElement("strong");
  title.textContent = `${order.order_id} - ${order.product_name}`;
  selectedOrderInfoEl.appendChild(title);

  orderDetailsEl.classList.remove("hidden");
  orderDetailsEl.innerHTML = "";

  const fields = [
    ["Status", order.status],
    ["Order Date", order.order_date],
    ["Expected Delivery", order.expected_delivery || "Not available"],
    ["Tracking ID", order.tracking_id || "Not available"],
  ];

  for (const [label, value] of fields) {
    const span = document.createElement("span");
    span.textContent = `${label}: ${value}`;
    orderDetailsEl.appendChild(span);
  }
}

function selectOrder(order) {
  selectedOrder = order;
  document.querySelectorAll(".order-card").forEach((el) => {
    el.classList.toggle("active", el.dataset.orderId === order.order_id);
  });
  renderOrderDetails(order);
}

async function loadOrders() {
  try {
    const response = await fetch("/api/orders");
    if (!response.ok) {
      throw new Error("Failed to load orders");
    }
    const orders = await response.json();
    ordersListEl.innerHTML = "";

    if (!orders.length) {
      ordersListEl.innerHTML = '<p class="muted">No orders found.</p>';
      return;
    }

    orders.forEach((order, index) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "order-card";
      btn.dataset.orderId = order.order_id;

      const top = document.createElement("div");
      top.className = "order-card-top";
      const idSpan = document.createElement("span");
      idSpan.textContent = order.order_id;
      const statusSpan = document.createElement("span");
      statusSpan.className = "status-pill";
      statusSpan.textContent = order.status;
      top.append(idSpan, statusSpan);

      const name = document.createElement("div");
      name.className = "muted";
      name.textContent = order.product_name;

      btn.append(top, name);
      btn.addEventListener("click", () => selectOrder(order));
      ordersListEl.appendChild(btn);

      if (index === 0) {
        selectOrder(order);
      }
    });
  } catch (error) {
    ordersListEl.innerHTML = '<p class="muted">Could not load orders.</p>';
  }
}

chatFormEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!selectedOrder) {
    appendMessage("system", "Please select an order first.");
    return;
  }

  const message = messageInputEl.value.trim();
  if (!message) {
    return;
  }

  appendMessage("user", message);
  messageInputEl.value = "";
  sendBtnEl.disabled = true;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: sessionId,
        order_id: selectedOrder.order_id,
        message,
      }),
    });

    const payload = await response.json();
    if (!response.ok) {
      appendMessage("system", payload.detail || "Request failed.");
      return;
    }

    appendMessage("ai", payload.answer, payload.needs_human_support);
  } catch (error) {
    appendMessage("system", "Network error while contacting assistant.");
  } finally {
    sendBtnEl.disabled = false;
    messageInputEl.focus();
  }
});

clearChatBtnEl.addEventListener("click", async () => {
  try {
    await fetch(`/api/sessions/${encodeURIComponent(sessionId)}`, {
      method: "DELETE",
    });
  } finally {
    chatMessagesEl.innerHTML = "";
    appendMessage("system", "Conversation cleared.");
  }
});

loadOrders();
