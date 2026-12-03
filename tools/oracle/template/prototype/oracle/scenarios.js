// Copyright 2026 Jani Tarvainen
// SPDX-License-Identifier: Apache-2.0

// The oracle's scenarios: the prototype's behaviour, named, with checks.
// Each acts as a person would and checks what the page shows, only through
// `p` (kit/types.js, Page). The same scenarios run on the built pages.

import { designed, scenario, traverse } from "./kit/scenario.js";

scenario("a note typed and added shows in the list, and opens", async (p, check) => {
  await p.find("#notes button", "Buy milk");
  p.type("#new", "Water the plants");
  await p.press("#add button", "Add");
  const added = await p.find("#notes button", "Water the plants");
  check("the new note is in the list", !!added);
  check("the field is empty again", p.d.querySelector("#new").value === "");
  await p.press("#notes button", "Water the plants");
  const open = await p.one("dialog#note[open]");
  check("the note opens in a dialog", !!open);
  check("the dialog is headed Note", p.d.getElementById("note-h").textContent === "Note");
  check("the dialog shows the note", p.d.getElementById("note-text").textContent === "Water the plants");
  await p.press("#note-close", "Close");
  check("Close closes it", !p.d.querySelector("dialog#note[open]"));
});

scenario("About is an address of its own, and back returns to the notes", async (p, check) => {
  await p.find("#notes button", "Buy milk");
  p.byText("nav a", "About").click();
  check("About is shown", !!(await p.find("h1", "About")));
  check("its address is /about", p.route() === "/about");
  await traverse(p, () => p.back());
  check("back shows the notes", !!(await p.find("h1", "Notes")));
  check("back's address is /", p.route() === "/");
});

designed("About lists the keys", "the key list is designed in the prototype; the built page has none yet", async (p, check) => {
  await p.goto("/about");
  check("the keys are listed", p.all("#keys li").length === 2);
});
