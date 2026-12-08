(() => {
  const input = document.getElementById("search-input");
  const button = document.getElementById("search-button");
  const results = document.getElementById("search-results");
  const status = document.getElementById("search-status");
  if (!input || !button || !results || !status) return;

  let timer;
  let requestVersion = 0;
  let controller;

  function closeResults() {
    clearTimeout(timer);
    requestVersion++;
    controller?.abort();
    results.hidden = true;
    status.textContent = "";
  }

  function showMessage(text) {
    const item = document.createElement("li");
    item.className = "search-results-message";
    item.textContent = text;
    results.replaceChildren(item);
    results.hidden = false;
    status.textContent = text;
  }

  async function search() {
    closeResults();
    const version = requestVersion;
    const text = input.value.trim();
    if (text.length < 3) return;

    const url = new URL(input.dataset.searchUrl, window.location.origin);
    url.searchParams.set("q", text);
    controller = new AbortController();
    status.textContent = "Идёт поиск…";

    try {
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) throw new Error(`Ошибка поиска: ${response.status}`);
      const data = await response.json();
      // Поздний ответ не должен заменять результаты нового запроса.
      if (version !== requestVersion) return;

      if (data.results.length === 0) {
        showMessage("Ничего не найдено");
        return;
      }

      const items = data.results.map((question) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = question.url;
        link.textContent = question.title;
        item.append(link);
        return item;
      });

      results.replaceChildren(...items);
      results.hidden = false;
      status.textContent = `Найдено вопросов: ${items.length}`;
    } catch (error) {
      if (version !== requestVersion || error.name === "AbortError") return;
      console.error(error);
      showMessage("Не удалось выполнить поиск. Попробуйте ещё раз.");
    }
  }

  input.addEventListener("input", () => {
    closeResults();
    if (input.value.trim().length >= 3) timer = setTimeout(search, 300);
  });

  button.addEventListener("click", search);
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      search();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeResults();
  });
  document.addEventListener("click", (event) => {
    if (!event.target.closest(".header-search")) closeResults();
  });
})();
