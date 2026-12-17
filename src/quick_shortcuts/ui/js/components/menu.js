import { $$ } from "../dom.js";

/** Menu suspenso: um botão que mostra/esconde uma lista de opções. */
export class Menu {
	constructor(button, list) {
		this.button = button;
		this.list = list;

		button.onclick = () => (this.isOpen ? this.close() : this.open());
		list.addEventListener("click", () => this.close());
		list.addEventListener("keydown", (e) => this.#onKey(e));
		document.addEventListener("pointerdown", (e) => {
			if (!button.contains(e.target) && !list.contains(e.target)) this.close();
		});
	}

	get isOpen() {
		return !this.list.hidden;
	}

	open() {
		this.#toggle(true);
		this.#items()[0]?.focus();
	}

	/** Retorna true se havia um menu aberto para fechar. */
	close() {
		if (!this.isOpen) return false;

		const hadFocus = this.list.contains(document.activeElement);
		this.#toggle(false);
		if (hadFocus) this.button.focus();

		return true;
	}

	#toggle(open) {
		this.list.hidden = !open;
		this.button.setAttribute("aria-expanded", String(open));
	}

	#items() {
		return $$("button:not([hidden])", this.list);
	}

	#onKey(e) {
		const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
		if (e.key === "Tab") this.close();
		if (!step) return;

		e.preventDefault();
		const items = this.#items();
		const index = items.indexOf(document.activeElement);
		items[(index + step + items.length) % items.length]?.focus();
	}
}
