"use strict";

const search = document.querySelector("input");
const statusLine = document.querySelector("output");
const body = document.querySelector("tbody");
const headers = document.querySelectorAll("button[data-key]");
const dollars = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
let awards = [];
let key = "date";
let ascending = true;

function render() {
  const query = search.value.trim().toLowerCase();
  const matches = awards.filter(a =>
    [a.piid, a.date, a.office, a.vendor, a.value, dollars.format(a.value)]
      .some(field => String(field).toLowerCase().includes(query)));
  matches.sort((a, b) => {
    const order = key === "value" ? a.value - b.value : a[key].localeCompare(b[key]);
    return ascending ? order : -order;
  });
  for (const header of headers) {
    if (header.dataset.key === key) {
      header.dataset.direction = ascending ? "ascending" : "descending";
      header.parentElement.setAttribute("aria-sort", header.dataset.direction);
    } else {
      delete header.dataset.direction;
      header.parentElement.removeAttribute("aria-sort");
    }
  }
  body.replaceChildren();
  for (const award of matches) {
    const row = body.insertRow();
    const link = document.createElement("a");
    link.href = award.source;
    link.textContent = award.piid;
    row.insertCell().append(link);
    for (const field of ["date", "office", "vendor"]) row.insertCell().textContent = award[field];
    const value = row.insertCell();
    value.className = "numeric";
    value.textContent = dollars.format(award.value);
  }
  statusLine.textContent = matches.length ? matches.length + " of " + awards.length + " awards" : "No matching awards";
}

fetch("data/us-census/awards.json").then(response => {
  if (!response.ok) throw new Error(response.status);
  return response.json();
}).then(data => {
  awards = data;
  render();
  search.disabled = false;
  search.addEventListener("input", render);
  for (const header of headers) {
    header.addEventListener("click", () => {
      ascending = key !== header.dataset.key || !ascending;
      key = header.dataset.key;
      render();
    });
  }
}).catch(() => {
  statusLine.textContent = "Could not load awards. Try reloading the page.";
});
