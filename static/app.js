const state = {
  students: [],
  gradeFilter: "ALL",
  editingRoll: null,
  deletingRoll: null,
  highlightRoll: null,
  statNumbers: { total: 0, average: 0, highest: 0, lowest: 0 },
};

const els = {
  statTotal: document.getElementById("statTotal"),
  statAvg: document.getElementById("statAvg"),
  statHigh: document.getElementById("statHigh"),
  statLow: document.getElementById("statLow"),
  statTopper: document.getElementById("statTopper"),
  searchInput: document.getElementById("searchInput"),
  sortSelect: document.getElementById("sortSelect"),
  filterPills: document.querySelectorAll(".pill"),
  tbody: document.getElementById("studentTableBody"),
  emptyState: document.getElementById("emptyState"),
  addBtn: document.getElementById("addBtn"),
  sampleBtn: document.getElementById("sampleBtn"),
  studentModal: document.getElementById("studentModal"),
  modalTitle: document.getElementById("modalTitle"),
  studentForm: document.getElementById("studentForm"),
  rollInput: document.getElementById("rollInput"),
  nameInput: document.getElementById("nameInput"),
  ageInput: document.getElementById("ageInput"),
  courseInput: document.getElementById("courseInput"),
  marksInput: document.getElementById("marksInput"),
  emailInput: document.getElementById("emailInput"),
  formError: document.getElementById("formError"),
  closeModalBtn: document.getElementById("closeModalBtn"),
  cancelModalBtn: document.getElementById("cancelModalBtn"),
  deleteModal: document.getElementById("deleteModal"),
  deleteMessage: document.getElementById("deleteMessage"),
  closeDeleteBtn: document.getElementById("closeDeleteBtn"),
  cancelDeleteBtn: document.getElementById("cancelDeleteBtn"),
  confirmDeleteBtn: document.getElementById("confirmDeleteBtn"),
  toastStack: document.getElementById("toastStack"),
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function gradeClass(grade) {
  if (grade === "A+") return "grade-a-plus";
  if (grade === "A") return "grade-a";
  if (grade === "B") return "grade-b";
  if (grade === "C") return "grade-c";
  if (grade === "D") return "grade-d";
  return "grade-f";
}

function showToast(message, isError = false) {
  const toast = document.createElement("div");
  toast.className = `toast${isError ? " error" : ""}`;
  toast.textContent = message;
  els.toastStack.appendChild(toast);

  setTimeout(() => {
    toast.classList.add("leaving");
    setTimeout(() => toast.remove(), 220);
  }, 3000);
}

function animateNumber(el, from, to, decimals = 0, duration = 450) {
  const start = performance.now();
  function tick(now) {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const val = from + (to - from) * eased;
    el.textContent = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toString();
    if (progress < 1) {
      requestAnimationFrame(tick);
    }
  }
  requestAnimationFrame(tick);
}

function updateStats(stats) {
  const prev = state.statNumbers;
  animateNumber(els.statTotal, prev.total, stats.total, 0);
  animateNumber(els.statAvg, prev.average, stats.average, 2);
  animateNumber(els.statHigh, prev.highest, stats.highest, 2);
  animateNumber(els.statLow, prev.lowest, stats.lowest, 2);

  state.statNumbers = {
    total: stats.total,
    average: stats.average,
    highest: stats.highest,
    lowest: stats.lowest,
  };

  if (stats.toppers && stats.toppers.length > 0) {
    els.statTopper.textContent = stats.toppers.map((t) => `${t.name} (${t.roll_no})`).join(", ");
  } else {
    els.statTopper.textContent = "No records yet";
  }
}

function filteredStudents() {
  if (state.gradeFilter === "ALL") return state.students;
  if (state.gradeFilter === "OTHER") {
    return state.students.filter((s) => ["C", "D", "F"].includes(s.grade));
  }
  return state.students.filter((s) => s.grade === state.gradeFilter);
}

function renderTable() {
  const rows = filteredStudents();
  els.tbody.innerHTML = "";

  if (rows.length === 0) {
    els.emptyState.classList.remove("hidden");
    return;
  }
  els.emptyState.classList.add("hidden");

  rows.forEach((student, idx) => {
    const tr = document.createElement("tr");
    tr.dataset.roll = student.roll_no;
    tr.style.setProperty("--i", idx);
    if (state.highlightRoll === student.roll_no) {
      tr.classList.add("row-highlight");
    }

    const emailLine = student.email
      ? `<div class="student-email">${escapeHtml(student.email)}</div>`
      : "";

    tr.innerHTML = `
      <td><span class="roll-tag">${escapeHtml(student.roll_no)}</span></td>
      <td>
        <div class="student-name">${escapeHtml(student.name)}</div>
        ${emailLine}
      </td>
      <td>${student.age}</td>
      <td>${escapeHtml(student.course)}</td>
      <td class="marks-cell">
        <span class="marks-num">${Number(student.marks).toFixed(2)}</span>
        <div class="bar-track">
          <div class="bar-fill" data-width="${student.marks}%"></div>
        </div>
      </td>
      <td><span class="grade-pill ${gradeClass(student.grade)}">${escapeHtml(student.grade)}</span></td>
      <td class="col-actions">
        <button class="action-btn edit" type="button">Edit</button>
        <button class="action-btn delete" type="button">Delete</button>
      </td>
    `;

    tr.querySelector(".edit").addEventListener("click", () => openEditModal(student));
    tr.querySelector(".delete").addEventListener("click", () => openDeleteModal(student));
    els.tbody.appendChild(tr);
  });

  state.highlightRoll = null;

  // Trigger marks bar width transitions on next frame
  requestAnimationFrame(() => {
    els.tbody.querySelectorAll(".bar-fill").forEach((bar) => {
      bar.style.width = bar.dataset.width;
    });
  });
}

async function fetchStudents() {
  const params = new URLSearchParams({
    q: els.searchInput.value.trim(),
    sort: els.sortSelect.value,
  });
  try {
    const res = await fetch(`/api/students?${params.toString()}`);
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "Failed to load records", true);
      return;
    }
    state.students = data.students;
    updateStats(data.stats);
    renderTable();
  } catch {
    showToast("Could not connect to server", true);
  }
}

function showModal(backdrop) {
  backdrop.classList.remove("hidden");
  requestAnimationFrame(() => backdrop.classList.add("open"));
}

function hideModal(backdrop) {
  backdrop.classList.remove("open");
  setTimeout(() => backdrop.classList.add("hidden"), 220);
}

function openAddModal() {
  state.editingRoll = null;
  els.modalTitle.textContent = "Add Student";
  els.studentForm.reset();
  els.rollInput.disabled = false;
  els.formError.classList.add("hidden");
  showModal(els.studentModal);
  setTimeout(() => els.rollInput.focus(), 60);
}

function openEditModal(student) {
  state.editingRoll = student.roll_no;
  els.modalTitle.textContent = `Edit ${student.roll_no}`;
  els.rollInput.value = student.roll_no;
  els.rollInput.disabled = true;
  els.nameInput.value = student.name;
  els.ageInput.value = student.age;
  els.courseInput.value = student.course;
  els.marksInput.value = student.marks;
  els.emailInput.value = student.email || "";
  els.formError.classList.add("hidden");
  showModal(els.studentModal);
  setTimeout(() => els.nameInput.focus(), 60);
}

function openDeleteModal(student) {
  state.deletingRoll = student.roll_no;
  els.deleteMessage.textContent = `Delete ${student.name} (${student.roll_no})? This cannot be undone.`;
  showModal(els.deleteModal);
}

els.studentForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  els.formError.classList.add("hidden");

  const payload = {
    roll_no: els.rollInput.value.trim(),
    name: els.nameInput.value.trim(),
    age: els.ageInput.value,
    course: els.courseInput.value.trim(),
    marks: els.marksInput.value,
    email: els.emailInput.value.trim(),
  };

  const isEdit = Boolean(state.editingRoll);
  const url = isEdit
    ? `/api/students/${encodeURIComponent(state.editingRoll)}`
    : "/api/students";

  try {
    const res = await fetch(url, {
      method: isEdit ? "PUT" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      els.formError.textContent = data.error || "Something went wrong.";
      els.formError.classList.remove("hidden");
      return;
    }

    state.highlightRoll = data.student.roll_no;
    hideModal(els.studentModal);
    showToast(isEdit ? `Updated ${data.student.roll_no}` : `Added ${data.student.name}`);
    await fetchStudents();
  } catch {
    els.formError.textContent = "Network error while saving.";
    els.formError.classList.remove("hidden");
  }
});

els.confirmDeleteBtn.addEventListener("click", async () => {
  const roll = state.deletingRoll;
  if (!roll) return;

  const row = els.tbody.querySelector(`tr[data-roll="${CSS.escape(roll)}"]`);
  if (row) row.classList.add("row-removing");

  try {
    const res = await fetch(`/api/students/${encodeURIComponent(roll)}`, {
      method: "DELETE",
    });
    const data = await res.json();
    hideModal(els.deleteModal);
    if (!res.ok) {
      showToast(data.error || "Could not delete student", true);
      return;
    }
    showToast(`Deleted ${roll}`);
    setTimeout(fetchStudents, 180);
  } catch {
    hideModal(els.deleteModal);
    showToast("Network error while deleting", true);
  }
});

els.sampleBtn.addEventListener("click", async () => {
  els.sampleBtn.classList.add("is-loading");
  try {
    const res = await fetch("/api/sample", { method: "POST" });
    const data = await res.json();
    showToast(
      data.added > 0
        ? `Loaded ${data.added} sample record(s)`
        : "Sample records already exist"
    );
    await fetchStudents();
  } catch {
    showToast("Could not load sample data", true);
  } finally {
    els.sampleBtn.classList.remove("is-loading");
  }
});

let searchTimer = null;
els.searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(fetchStudents, 180);
});

els.sortSelect.addEventListener("change", fetchStudents);

els.filterPills.forEach((pill) => {
  pill.addEventListener("click", () => {
    els.filterPills.forEach((p) => p.classList.remove("active"));
    pill.classList.add("active");
    state.gradeFilter = pill.dataset.grade;
    renderTable();
  });
});

els.addBtn.addEventListener("click", openAddModal);
els.closeModalBtn.addEventListener("click", () => hideModal(els.studentModal));
els.cancelModalBtn.addEventListener("click", () => hideModal(els.studentModal));
els.closeDeleteBtn.addEventListener("click", () => hideModal(els.deleteModal));
els.cancelDeleteBtn.addEventListener("click", () => hideModal(els.deleteModal));

[els.studentModal, els.deleteModal].forEach((backdrop) => {
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) hideModal(backdrop);
  });
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (!els.studentModal.classList.contains("hidden")) hideModal(els.studentModal);
    if (!els.deleteModal.classList.contains("hidden")) hideModal(els.deleteModal);
  }
});

fetchStudents();
