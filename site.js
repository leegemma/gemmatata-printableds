function followSavedSectionLink() {
  const link = document.getElementById(window.location.hash.slice(1));
  if (link?.matches("a[data-collection-link]")) window.location.replace(link.href);
}

followSavedSectionLink();
window.addEventListener("hashchange", followSavedSectionLink);

const status = document.querySelector("[data-copy-status]");
for (const button of document.querySelectorAll("[data-copy]")) {
  button.hidden = false;
  const label = button.textContent;
  let resetLabel;
  button.addEventListener("click", async () => {
    const url = button.dataset.copy;
    try {
      await navigator.clipboard.writeText(url);
      button.textContent = "복사 완료";
      status.textContent = "서식 페이지 링크를 복사했어요.";
      clearTimeout(resetLabel);
      resetLabel = setTimeout(() => { button.textContent = label; }, 2500);
    } catch {
      window.prompt("서식 페이지 주소를 복사하세요.", url);
    }
  });
}
