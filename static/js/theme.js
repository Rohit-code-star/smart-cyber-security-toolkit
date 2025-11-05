document.addEventListener("DOMContentLoaded", function () {
  const KEY = 'sct_theme';
  const root = document.documentElement;
  const btn = document.getElementById('btn-theme');

  if (!btn) {
      console.error("Theme toggle button not found!");
      return;
  }

  function applyTheme(theme) {
      if (theme === 'dark') {
          root.setAttribute('data-theme', 'dark');
          btn.textContent = '☀️ Light Mode';
      } else {
          root.setAttribute('data-theme', 'light');
          btn.textContent = '🌙 Dark Mode';
      }
  }

  let saved = localStorage.getItem(KEY) || 'light';
  applyTheme(saved);

  btn.addEventListener('click', () => {
      const newTheme = (root.getAttribute('data-theme') === 'dark') ? 'light' : 'dark';
      localStorage.setItem(KEY, newTheme);
      applyTheme(newTheme);
  });
});

// Auto-hide toast after 3 seconds
setTimeout(() => {
    document.querySelectorAll(".toast").forEach(t => {
        t.style.opacity = "0";
        t.style.transform = "translateY(-10px)";
        setTimeout(() => t.remove(), 300);
    });
}, 3000);

// Show loader when forms submit
document.addEventListener("submit", () => {
    const loader = document.getElementById("loader-screen");
    if (loader) loader.style.display = "flex";
});
