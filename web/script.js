const MODEL_PATH = "../model/reward_model.json";

const reportInput = document.getElementById("reportInput");
const modelInput = document.getElementById("modelInput");
const filterTarget = document.getElementById("filterTarget");
const summary = document.getElementById("summary");
const tableContainer = document.getElementById("tableContainer");
const statusText = document.getElementById("statusText");
const sampleBlock = document.getElementById("sampleBlock");

const sampleJson = {
  crews: [
    {
      crew_id: "ALPHA-1",
      missions: [
        { target_type: 2, action_type: 0, distance_km: 12.5, operation_time: 1 },
        { target_type: 1, action_type: 1, distance_km: 4.1, operation_time: 0 },
      ],
    },
    {
      crew_id: "BRAVO-3",
      missions: [
        { target_type: 3, action_type: 0, distance_km: 18.2, operation_time: 1 },
      ],
    },
  ],
};

sampleBlock.textContent = JSON.stringify(sampleJson, null, 2);

let model = null;
let reportData = null;

async function loadModel() {
  try {
    const res = await fetch(MODEL_PATH);
    if (!res.ok) {
      throw new Error("Model not found");
    }
    model = await res.json();
    statusText.textContent = "Модель завантажена автоматично.";
  } catch (err) {
    statusText.textContent =
      "Не вдалося завантажити модель автоматично. Завантажте файл reward_model.json вручну.";
    console.error(err);
  }
}

function normalizeDistance(distanceKm) {
  const { min, max } = model.distance_scaler;
  const scaled = (distanceKm - min) / (max - min);
  return Math.min(1, Math.max(0, scaled));
}

function predictScore(mission) {
  const features = [
    mission.target_type,
    mission.action_type,
    normalizeDistance(mission.distance_km),
    mission.operation_time,
  ];

  const score = features.reduce(
    (acc, value, idx) => acc + value * model.coefficients[idx],
    model.intercept
  );

  return Math.max(0, score);
}

function parseReport(raw) {
  if (Array.isArray(raw)) {
    return raw;
  }
  if (raw && Array.isArray(raw.crews)) {
    return raw.crews;
  }
  throw new Error("Невідома структура JSON-звіту");
}

function filterMissions(missions, targetFilter) {
  if (targetFilter === "all") {
    return missions;
  }
  return missions.filter(
    (mission) => String(mission.target_type) === targetFilter
  );
}

function renderSummary(crewRows, targetFilter) {
  const totalCrews = crewRows.length;
  const totalPoints = crewRows.reduce((acc, row) => acc + row.totalScore, 0);
  const totalMissions = crewRows.reduce((acc, row) => acc + row.missionCount, 0);

  summary.innerHTML = "";
  const items = [
    { label: "Екіпажів у звіті", value: totalCrews },
    { label: "Місій (з фільтром)", value: totalMissions },
    { label: "Сумарні бали", value: totalPoints.toFixed(1) },
    { label: "Фільтр", value: targetFilter === "all" ? "Усі" : targetFilter },
  ];

  for (const item of items) {
    const row = document.createElement("div");
    row.className = "stat";
    row.innerHTML = `<span>${item.label}</span><strong>${item.value}</strong>`;
    summary.appendChild(row);
  }
}

function renderTable(crewRows) {
  if (!crewRows.length) {
    tableContainer.textContent = "Немає даних за вибраним фільтром.";
    return;
  }

  const topScore = crewRows[0].totalScore;
  const html = [
    '<table class="fade-in">',
    "<thead><tr><th>Екіпаж</th><th>Місій</th><th>Бали</th></tr></thead>",
    "<tbody>",
  ];

  for (const row of crewRows) {
    const highlight = row.totalScore >= topScore ? "highlight" : "";
    html.push(
      `<tr class="${highlight}"><td>${row.crewId}</td><td>${row.missionCount}</td><td>${row.totalScore.toFixed(1)}</td></tr>`
    );
  }

  html.push("</tbody></table>");
  tableContainer.innerHTML = html.join("");
}

function processReport() {
  if (!model || !reportData) {
    return;
  }

  const targetFilter = filterTarget.value;
  const crewRows = reportData.map((crew) => {
    const filtered = filterMissions(crew.missions || [], targetFilter);
    const totalScore = filtered.reduce(
      (acc, mission) => acc + predictScore(mission),
      0
    );

    return {
      crewId: crew.crew_id || crew.id || "Без ID",
      missionCount: filtered.length,
      totalScore,
    };
  });

  crewRows.sort((a, b) => b.totalScore - a.totalScore);
  renderSummary(crewRows, targetFilter);
  renderTable(crewRows);
}

reportInput.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) {
    return;
  }

  try {
    const text = await file.text();
    const raw = JSON.parse(text);
    reportData = parseReport(raw);
    processReport();
  } catch (err) {
    tableContainer.textContent = "Помилка читання JSON. Перевірте файл.";
    console.error(err);
  }
});

modelInput.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) {
    return;
  }
  try {
    const text = await file.text();
    model = JSON.parse(text);
    statusText.textContent = "Модель завантажена вручну.";
    processReport();
  } catch (err) {
    statusText.textContent = "Помилка читання файлу моделі.";
    console.error(err);
  }
});

filterTarget.addEventListener("change", processReport);

loadModel();
