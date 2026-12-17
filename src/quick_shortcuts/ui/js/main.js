// Ponto de entrada: monta as telas, recebe eventos do Python e controla a navegação.
import { backend, whenReady } from "./backend.js";
import { Drawer } from "./components/drawer.js";
import { dismissDialog, toast } from "./components/feedback.js";
import { $, $$ } from "./dom.js";
import { uiIcon } from "./icons.js";
import { State } from "./state.js";
import { DetailView } from "./views/detail.js";
import { EditorView } from "./views/editor.js";
import { HomeView } from "./views/home.js";
import { SettingsView } from "./views/settings.js";

class App {
	constructor() {
		this.state = new State();
		this.current = null;

		this.home = new HomeView(this.state, {
			onOpen: (id) => this.openShortcut(id),
			onAdd: () => this.editor.openNew(),
			onSettings: () => this.settings.open(),
		});

		this.detail = new DetailView(this.state, {
			onBack: () => this.goHome(),
			onEdit: (id) => this.editor.openEdit(id),
		});

		this.editor = new EditorView(this.state, {
			onSaved: (item, created) => this.#onSaved(item, created),
			onDeleted: () => this.goHome(),
		});

		this.settings = new SettingsView(this.state);

		this.state.addEventListener("change", (e) => this.#onStateChange(e.detail));
		document.addEventListener("keydown", (e) => this.#onKey(e));
	}

	async start() {
		await whenReady();
		this.state.load(await backend.ready());
		this.goHome();
	}

	goHome() {
		this.current = null;
		$("#detail").hidden = true;
		$("#home").hidden = false;
		this.home.render();
	}

	openShortcut(id) {
		this.current = id;
		$("#home").hidden = true;
		$("#detail").hidden = false;
		this.detail.show(id);
	}

	/** Eventos vindos do Python (em lotes). */
	receive(batch) {
		const output = new Map();
		let catalogChanged = false;
		for (const ev of batch) {
			switch (ev.event) {
				case "output":
					if (!output.has(ev.id)) output.set(ev.id, []);
					output.get(ev.id).push(ev.line);
					break;
				case "status":
					this.state.patch(ev.id, { status: ev.status });
					break;
				case "busy":
					this.state.patch(ev.id, { busy: ev.busy, label: ev.label });
					break;
				case "catalog":
					catalogChanged = true;
					break;
			}
		}

		if (this.current && output.has(this.current)) this.detail.appendOutput(output.get(this.current));
		if (catalogChanged) this.#reloadCatalog();
	}

	async #reloadCatalog() {
		this.state.setShortcuts(await backend.list_shortcuts());
	}

	#onStateChange({ type, id }) {
		if (type === "catalog") {
			if (this.current && !this.state.get(this.current)) return this.goHome();
			if (this.current) this.detail.render();
			else this.home.render();
		} else if (type === "item") {
			if (this.current === id) this.detail.render();
			else if (!this.current) this.home.update(id);
		}
	}

	#onSaved(item, created) {
		const others = this.state.shortcuts.filter((s) => s.id !== item.id);
		this.state.setShortcuts(
			created ? [...others, item] : this.state.shortcuts.map((s) => (s.id === item.id ? item : s))
		);

		toast(created ? `Atalho “${item.name}” criado.` : "Alterações salvas.");
		if (created) this.openShortcut(item.id);
	}

	#onKey(e) {
		if (e.key === "Escape") {
			if (dismissDialog() || Drawer.closeTop() || this.detail.openMenu.close()) return;
			if (this.current) this.goHome();
		} else if ((e.ctrlKey || e.metaKey) && e.key === "s" && this.editor.isOpen) {
			e.preventDefault();
			this.editor.save();
		} else if ((e.ctrlKey || e.metaKey) && e.key === "n" && !this.editor.isOpen) {
			e.preventDefault();
			this.editor.openNew();
		}
	}
}

window.addEventListener("unhandledrejection", (e) => {
	const msg = e.reason?.message || String(e.reason || "erro desconhecido");
	toast(`Erro: ${msg}`, "err");
});

for (const el of $$("[data-icon]")) el.prepend(uiIcon(el.dataset.icon));
for (const el of $$("[data-logo]")) el.replaceWith($("#logo-tpl").content.firstElementChild.cloneNode(true));

const app = new App();
window.qs = app;
app.start();
