// SkillentHub - simple vanilla JS helpers

async function fetchUnreadNotifications() {
  const badge = document.getElementById("notifBadge");
  if (!badge) return;

  try {
    const res = await fetch("/notifications/unread_count", { credentials: "same-origin" });
    const data = await res.json();
    if (!data.ok) return;

    const count = Number(data.unread_count || 0);
    if (count > 0) {
      badge.textContent = String(count);
      badge.classList.remove("hidden");
    } else {
      badge.classList.add("hidden");
    }
  } catch (e) {
    // silently ignore for a simple project
  }
}

function setupLikeButtons() {
  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("button[data-action='toggle-like']");
    if (!btn) return;

    const postEl = btn.closest("[data-post-id]");
    if (!postEl) return;
    const postId = postEl.getAttribute("data-post-id");

    btn.disabled = true;
    try {
      const res = await fetch(`/posts/${postId}/like`, {
        method: "POST",
        credentials: "same-origin",
        headers: { "X-Requested-With": "fetch" },
      });
      const data = await res.json();
      if (!data.ok) return;

      const likeCountEl = postEl.querySelector(".like-count");
      if (likeCountEl) likeCountEl.textContent = String(data.likes_count);

      if (data.liked) {
        btn.classList.add("liked");
        btn.textContent = "Unlike";
      } else {
        btn.classList.remove("liked");
        btn.textContent = "Like";
      }
    } finally {
      btn.disabled = false;
    }
  });
}

function setupCommentForms() {
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("form[data-action='add-comment']");
    if (!form) return;

    e.preventDefault();
    const postEl = form.closest("[data-post-id]");
    if (!postEl) return;
    const postId = postEl.getAttribute("data-post-id");

    const input = form.querySelector("input[name='content']");
    const content = input ? input.value.trim() : "";
    if (!content) return;

    const formData = new FormData();
    formData.append("content", content);

    const submitBtn = form.querySelector("button[type='submit']");
    if (submitBtn) submitBtn.disabled = true;

    try {
      const res = await fetch(`/posts/${postId}/comment`, {
        method: "POST",
        credentials: "same-origin",
        body: formData,
        headers: { "X-Requested-With": "fetch" },
      });

      const data = await res.json();
      if (!data.ok) return;

      // Update comment count
      const commentCountEl = postEl.querySelector(".comment-count");
      if (commentCountEl) commentCountEl.textContent = String(data.comments_count);

      // Append comment to list
      const list = postEl.querySelector(".comment-list");
      if (list && data.comment) {
        const div = document.createElement("div");
        div.className = "comment";
        div.innerHTML = `<strong>${escapeHtml(data.comment.author_name)}</strong> <span class="muted small">${escapeHtml(
          data.comment.created_at
        )}</span><div>${escapeHtml(data.comment.content)}</div>`;
        list.prepend(div);
      }

      // Reset input
      if (input) input.value = "";
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

document.addEventListener("DOMContentLoaded", () => {
  fetchUnreadNotifications();
  setupLikeButtons();
  setupCommentForms();
});

