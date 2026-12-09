const configElement = document.getElementById("realtime-config");
const config = JSON.parse(configElement.textContent);

const client = new Centrifuge(config.url, {
  token: config.token,
});

client.on("connected", () => {
  console.log("Подключились к Centrifugo");
});

client.on("error", (ctx) => {
  console.error("Ошибка подключения:", ctx);
});

const subscription = client.newSubscription(config.channel);

subscription.on("subscribed", () => {
  console.log("Подписались на", config.channel);
});

subscription.on("error", (ctx) => {
  console.error("Ошибка подписки:", ctx);
});

const answersList = document.getElementById("answers-list");
const answersPagination = document.getElementById("answers-pagination");
let submittingAnswer = false;
document.querySelector(".answer-form")?.addEventListener("submit", () => {
  submittingAnswer = true;
});
const seenAnswers = new Set(
  Array.from(answersList.querySelectorAll(".answer-card"), (answer) => Number(answer.id.slice(7)))
);
// Обрабатываем события последовательно, чтобы запросы карточек не меняли их порядок.
let pendingAnswers = Promise.resolve();

async function showNewAnswer(data) {
  if (submittingAnswer) return;
  if (data.type !== "answer_created" || data.question_id !== config.question_id) return;
  const answerId = data.answer_id;
  if (!Number.isSafeInteger(answerId) || answerId <= 0 || seenAnswers.has(answerId)) return;

  if (config.page !== 1) {
    seenAnswers.add(answerId);
    alert("Появился новый ответ. Откройте первую страницу или обновите текущую, чтобы увидеть его.");
    return;
  }

  const response = await fetch(config.answers_url, { cache: "no-store" });
  if (!response.ok) throw new Error(`Не удалось загрузить ответ: ${response.status}`);

  const html = await response.text();
  if (submittingAnswer) return;
  const fragment = new DOMParser().parseFromString(html, "text/html");
  const updatedAnswers = fragment.getElementById("answers-list");
  const updatedPagination = fragment.getElementById("answers-pagination");
  if (!updatedAnswers || !updatedPagination) throw new Error("Некорректный блок ответов");
  answersList.replaceChildren(...updatedAnswers.childNodes);
  answersPagination.replaceChildren(...updatedPagination.childNodes);
  for (const answer of answersList.querySelectorAll(".answer-card")) {
    seenAnswers.add(Number(answer.id.slice(7)));
  }
  seenAnswers.add(answerId);
}

subscription.on("publication", ({ data }) => {
  pendingAnswers = pendingAnswers.then(() => showNewAnswer(data)).catch((error) => {
    console.error("Ошибка обновления ответов:", error);
    if (submittingAnswer) return;
    alert("Не удалось показать новый ответ. Обновите страницу.");
  });
});

subscription.subscribe();
client.connect();
