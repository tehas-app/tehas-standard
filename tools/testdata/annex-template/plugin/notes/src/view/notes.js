// The template annex's one view: a list of notes, drawn once.
customElements.define("notes-list", class extends HTMLElement {
  connectedCallback() {
    this.textContent = "No notes yet.";
  }
});
