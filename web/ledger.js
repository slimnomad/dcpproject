const focusKey = "traffic-tracker-filter-focus";
const previous = sessionStorage.getItem(focusKey);
if (previous) {
  sessionStorage.removeItem(focusKey);
  document.getElementById(previous)?.focus({ preventScroll: true });
}

for (const select of document.querySelectorAll("[data-auto-submit]")) {
  select.addEventListener("change", () => {
    sessionStorage.setItem(focusKey, select.id);
    select.form.requestSubmit();
  });
}

const dateFilter = document.querySelector(".date-filter");
if (dateFilter) {
  document.addEventListener("click", (event) => {
    if (dateFilter.open && !dateFilter.contains(event.target)) dateFilter.open = false;
  });
  dateFilter.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && dateFilter.open) {
      dateFilter.open = false;
      dateFilter.querySelector("summary").focus();
    }
  });
}
