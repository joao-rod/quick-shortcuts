import { $, h } from "../dom.js";
import { iconTile, uiIcon } from "../icons.js";
import { STATUS_LABELS } from "../state.js";

export class HomeView {
	constructor(state, { onOpen, onAdd, onSettings }) {
		this.state = state;
		this.el = $("#home");
		this.grid = $("#home-grid");
		this.onOpen = onOpen;
		$("#home-add").onclick = onAdd;
		$("#home-empty-add").onclick = onAdd;
		$("#home-settings").onclick = onSettings;
		this.onAdd = onAdd;
	}

	render() {
		const items = this.state.shortcuts;
		const empty = items.length === 0;

		$("#home-empty").hidden = !empty;
		$("#home-grid-wrap").hidden = empty;
		$("#home-add").hidden = empty;

		this.grid.replaceChildren(...items.map((item) => this.#card(item)), this.#addCard());
		this.#summary();
	}

	/** Atualiza só o status de um cartão (sem redesenhar a grade). */
	update(id) {
		const card = this.grid.querySelector(`[data-id="${CSS.escape(id)}"]`);
		const item = this.state.get(id);

		if (!card || !item) return;

		card.querySelector(".pill").replaceWith(this.#pill(item));
		this.#summary();
	}

	#summary() {
		const total = this.state.shortcuts.length;
		const running = this.state.runningCount;

		$("#home-summary").textContent = total
			? `${total} ${total === 1 ? "atalho" : "atalhos"} · ${running} rodando`
			: this.state.app.description || "";
	}

	#card(item) {
		return h("button", { class: "card", "data-id": item.id, onclick: () => this.onOpen(item.id), title: item.workdir },
			h("div", { class: "head" }, iconTile(item.icon), this.#pill(item)),
			h("div", {},
				h("div", { class: "name" }, item.name),
				item.description ? h("div", { class: "desc" }, item.description) : null,
			),
			h("div", { class: "path" }, item.workdir),
		);
	}

	#pill(item) {
		const s = this.state.displayStatus(item);

		return h("span", { class: "pill sm", "data-s": s }, h("span", { class: "dot" }), STATUS_LABELS[s]);
	}

	#addCard() {
		return h("button", { class: "card add", onclick: this.onAdd },
			h("span", { class: "plus" }, uiIcon("plus")),
			"Novo atalho",
		);
	}
}
