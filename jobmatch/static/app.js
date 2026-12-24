// Remote Job Matcher: browser client for the FastAPI backend.

const SAMPLE_CV = `Software engineering student with hands-on Python experience.
Skills: Python, JavaScript, HTML, CSS, React, SQL, Git, pytest, Docker basics.
Projects: built a RAG chatbot over PDF notes with LangChain and a FAISS vector database;
trained machine learning models with scikit-learn, Pandas and NumPy; contributed bug fixes to open source
projects on GitHub, including FastAPI services and CI/CD with GitHub Actions.
Strong written communication; comfortable working remotely across time zones.`;

const state = { jobs: [] };
const $ = (selector) => document.querySelector(selector);

const cvInput = $("#cv");
const jobList = $("#job-list");
const matchButton = $("#match-button");
const errorBox = $("#error");
const resultsBox = $("#results");

function chip(text, title) {
  const span = document.createElement("span");
  span.className = "chip";
  span.textContent = text;
  if (title) span.title = title;
  return span;
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = !message;
}

async function api(path, body) {
  const response = await fetch(path, {
    method: body ? "POST" : "GET",
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    const message = Array.isArray(detail.detail) ? detail.detail.map((d) => d.msg).join("; ") : detail.detail;
    throw new Error(message || `Request failed (${response.status})`);
  }
  return response.json();
}

function renderJobs() {
  jobList.replaceChildren(
    ...state.jobs.map((job, index) => {
      const item = document.createElement("li");
      const text = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = job.title;
      const company = document.createElement("div");
      company.className = "job-company";
      company.textContent = job.company || job.location || "";
      text.append(title, company);
      const remove = document.createElement("button");
      remove.type = "button";
      remove.textContent = "×";
      remove.setAttribute("aria-label", `Remove ${job.title}`);
      remove.addEventListener("click", () => {
        state.jobs.splice(index, 1);
        renderJobs();
      });
      item.append(text, remove);
      return item;
    }),
  );
  $("#job-count").textContent = state.jobs.length;
  updateButton();
}

function updateButton() {
  matchButton.disabled = !cvInput.value.trim() || state.jobs.length === 0;
}

let skillsTimer;
function refreshCvSkills() {
  clearTimeout(skillsTimer);
  skillsTimer = setTimeout(async () => {
    const box = $("#cv-skills");
    if (!cvInput.value.trim()) return box.replaceChildren();
    try {
      const skills = await api("/api/skills", { text: cvInput.value });
      box.replaceChildren(...skills.map((s) => chip(s.name, s.category)));
    } catch {
      box.replaceChildren();
    }
  }, 350);
}

function renderResults({ results }) {
  const template = $("#result-template");
  resultsBox.replaceChildren(
    ...results.map((result) => {
      const node = template.content.cloneNode(true);
      node.querySelector(".score").setAttribute("aria-label", `Match score ${result.score} out of 100`);
      node.querySelector(".score-value").textContent = result.score;
      const bar = node.querySelector(".bar");
      node.querySelector(".result-title").textContent = result.title;
      node.querySelector(".result-meta").textContent = [result.company, result.location].filter(Boolean).join(" · ");
      node.querySelector(".breakdown").textContent =
        `Skill coverage ${Math.round(result.skill_coverage * 100)}% · ` +
        `text similarity ${result.text_similarity.toFixed(2)}`;
      node.querySelector(".matched").append(...result.matched_skills.map((s) => chip(s.name, s.category)));
      node.querySelector(".missing").append(...result.missing_skills.map((s) => chip(s.name, s.category)));
      if (result.shared_keywords.length) {
        node.querySelector(".keywords").textContent = `Shared keywords: ${result.shared_keywords.join(", ")}`;
      }
      setTimeout(() => (bar.style.strokeDasharray = `${result.score} 100`), 50);
      return node;
    }),
  );
}

async function findMatches() {
  showError("");
  matchButton.disabled = true;
  matchButton.textContent = "Matching…";
  try {
    renderResults(await api("/api/match", { cv: cvInput.value, jobs: state.jobs }));
    resultsBox.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    showError(error.message);
  } finally {
    matchButton.textContent = "Find my best matches";
    updateButton();
  }
}

cvInput.addEventListener("input", () => {
  updateButton();
  refreshCvSkills();
});

$("#sample-cv").addEventListener("click", () => {
  cvInput.value = SAMPLE_CV;
  updateButton();
  refreshCvSkills();
});

$("#load-samples").addEventListener("click", async () => {
  showError("");
  try {
    state.jobs = await api("/api/sample-jobs");
    renderJobs();
  } catch (error) {
    showError(error.message);
  }
});

$("#job-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  state.jobs.push({
    title: form.get("title").trim(),
    company: form.get("company").trim(),
    description: form.get("description").trim(),
    location: "Remote",
  });
  event.target.reset();
  renderJobs();
});

matchButton.addEventListener("click", findMatches);
renderJobs();
