// PC 왼쪽 안내의 예시 질문: 누르면 그 방식으로 바꾸고 바로 물어본다. (chat.js는 건드리지 않음)
document.querySelectorAll(".intro-examples button").forEach((btn) => {
  btn.addEventListener("click", () => {
    const mode = document.querySelector(`[name=mode][value="${btn.dataset.mode}"]`);
    if (mode && !mode.checked) {
      mode.checked = true;
      mode.dispatchEvent(new Event("change", { bubbles: true }));
    }
    const input = document.getElementById("message");
    input.value = btn.textContent.trim();
    input.dispatchEvent(new Event("input", { bubbles: true }));
    document.getElementById("composer").requestSubmit();
  });
});
