// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The template's built page: the prototype's notes, drawn by a module, with
// real addresses under /app and its data from the server. The oracle runs
// the prototype's scenarios on it.

const BASE = "/app";

export const Page = {
  /** @param {{ window: any, document: any, fetch: typeof fetch }} o */
  start({ window, document, fetch }) {
    const view = document.getElementById("view");
    const dialog = document.getElementById("note");
    let notes = [];

    const go = (e) => {
      const a = e.target.closest("a[href]");
      if (!a || !a.getAttribute("href").startsWith(BASE)) return;
      e.preventDefault();
      window.history.pushState(null, "", a.getAttribute("href"));
      draw();
    };

    function list() {
      view.innerHTML = '<h1>Notes</h1><ul id="notes"></ul>'
        + '<form id="add"><input id="new" aria-label="New note" autocomplete="off"><button type="submit" disabled>Add</button></form>';
      const ul = view.querySelector("#notes");
      for (const n of notes) {
        const li = document.createElement("li");
        const b = document.createElement("button");
        b.type = "button";
        b.textContent = n;
        b.addEventListener("click", () => {
          document.getElementById("note-text").textContent = n;
          dialog.showModal();
        });
        li.append(b);
        ul.append(li);
      }
      const input = view.querySelector("#new"), add = view.querySelector("#add button");
      input.addEventListener("input", () => { add.disabled = !input.value.trim(); });
      view.querySelector("#add").addEventListener("submit", (e) => {
        e.preventDefault();
        notes.push(input.value.trim());
        draw();
      });
    }

    function about() {
      view.innerHTML = "<h1>About</h1><p>A list of notes, kept on this page.</p>";
    }

    function draw() {
      if (window.location.pathname === BASE + "/about") about(); else list();
    }

    const close = () => dialog.close();
    document.getElementById("note-close").addEventListener("click", close);
    document.addEventListener("click", go);
    window.addEventListener("popstate", draw);
    fetch(BASE + "/notes.json")
      .then((r) => r.json())
      .then((n) => { notes = n; draw(); document.body.removeAttribute("aria-busy"); });

    return {
      stop() {
        document.getElementById("note-close").removeEventListener("click", close);
        document.removeEventListener("click", go);
        window.removeEventListener("popstate", draw);
      },
    };
  },
};
