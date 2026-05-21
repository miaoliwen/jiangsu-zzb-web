const tabs = Array.from(document.querySelectorAll(".auth-tab"));
const panels = Array.from(document.querySelectorAll(".auth-panel"));
const authCard = document.querySelector(".auth-card");
const passwordToggles = Array.from(document.querySelectorAll(".toggle-password"));
const forms = Array.from(document.querySelectorAll(".auth-form"));
const authLauncher = document.querySelector(".auth-launcher");
const authModal = document.querySelector(".auth-modal");
const authClose = document.querySelector(".auth-close");
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function openAuthModal() {
  if (!authModal || !authLauncher) return;

  authModal.classList.add("is-open");
  authModal.setAttribute("aria-hidden", "false");
  authLauncher.setAttribute("aria-expanded", "true");
  document.body.classList.add("modal-open");

  window.setTimeout(() => {
    const firstInput = authModal.querySelector("input");
    firstInput?.focus();
  }, 120);
}

function closeAuthModal() {
  if (!authModal || !authLauncher) return;

  authModal.classList.remove("is-open");
  authModal.setAttribute("aria-hidden", "true");
  authLauncher.setAttribute("aria-expanded", "false");
  document.body.classList.remove("modal-open");
  authLauncher.focus();
}

function activatePanel(target) {
  tabs.forEach((tab) => {
    const isActive = tab.dataset.target === target;
    tab.classList.toggle("is-active", isActive);
    tab.setAttribute("aria-selected", String(isActive));
  });

  panels.forEach((panel) => {
    const isActive = panel.id === `panel-${target}`;
    panel.classList.toggle("is-active", isActive);
    panel.hidden = !isActive;
  });
}

tabs.forEach((tab) => {
  tab.addEventListener("click", () => activatePanel(tab.dataset.target));

  tab.addEventListener("keydown", (event) => {
    const currentIndex = tabs.indexOf(tab);

    if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
      event.preventDefault();

      const direction = event.key === "ArrowRight" ? 1 : -1;
      const nextIndex = (currentIndex + direction + tabs.length) % tabs.length;
      tabs[nextIndex].focus();
      activatePanel(tabs[nextIndex].dataset.target);
    }
  });
});

passwordToggles.forEach((button) => {
  button.addEventListener("click", () => {
    const input = button.parentElement?.querySelector("input");

    if (!input) return;

    const shouldShow = input.type === "password";
    input.type = shouldShow ? "text" : "password";
    button.textContent = shouldShow ? "隐藏" : "显示";
    button.setAttribute("aria-label", shouldShow ? "隐藏密码" : "显示密码");
  });
});

forms.forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();

    const submitButton = form.querySelector(".primary-button");
    const feedback = form.querySelector(".form-feedback");
    const mode = form.closest(".auth-panel")?.id === "panel-register" ? "register" : "login";

    if (!submitButton || !feedback) return;

    submitButton.disabled = true;
    submitButton.textContent = mode === "register" ? "正在创建..." : "正在登录...";
    feedback.textContent = mode === "register"
      ? "注册信息已提交，后续可接入真实短信与开户流程。"
      : "登录信息已提交，后续可接入真实鉴权服务。";

    window.setTimeout(() => {
      submitButton.disabled = false;
      submitButton.textContent = mode === "register" ? "立即注册" : "立即登录";
    }, 1200);
  });
});

authLauncher?.addEventListener("click", openAuthModal);
authClose?.addEventListener("click", (event) => {
  event.preventDefault();
  event.stopPropagation();
  closeAuthModal();
});

authModal?.addEventListener("click", (event) => {
  const target = event.target;

  if (target instanceof HTMLElement && target.dataset.close === "true") {
    closeAuthModal();
  }
});

window.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && authModal?.classList.contains("is-open")) {
    closeAuthModal();
  }
});

if (authCard && !prefersReducedMotion.matches) {
  authCard.addEventListener("pointermove", (event) => {
    const rect = authCard.getBoundingClientRect();
    const offsetX = event.clientX - rect.left;
    const offsetY = event.clientY - rect.top;
    const rotateY = ((offsetX / rect.width) - 0.5) * 7;
    const rotateX = (0.5 - (offsetY / rect.height)) * 6;

    authCard.style.setProperty("--mouse-x", `${(offsetX / rect.width) * 100}%`);
    authCard.style.setProperty("--mouse-y", `${(offsetY / rect.height) * 100}%`);
    authCard.style.setProperty("--rotate-x", `${rotateX}deg`);
    authCard.style.setProperty("--rotate-y", `${rotateY}deg`);
  });

  authCard.addEventListener("pointerleave", () => {
    authCard.style.setProperty("--mouse-x", "50%");
    authCard.style.setProperty("--mouse-y", "0%");
    authCard.style.setProperty("--rotate-x", "0deg");
    authCard.style.setProperty("--rotate-y", "0deg");
  });
}
