import { h } from "../dom.js";

const MAX_LINES = 2000;
const EMPTY_TEXT = "A saída dos comandos aparece aqui.";

export class ConsoleView {
	constructor(el) {
		this.el = el;
		this.clear();
	}

	clear() {
		this.el.replaceChildren(h("div", { class: "empty" }, EMPTY_TEXT));
	}

	render(lines) {
		if (!lines.length) return this.clear();

		this.el.replaceChildren(...lines.map((l) => this.#line(l)));
		this.el.scrollTop = this.el.scrollHeight;
	}

	append(lines) {
		if (!lines.length) return;

		this.el.querySelector(".empty")?.remove();
		const stick = this.el.scrollHeight - this.el.scrollTop - this.el.clientHeight < 40;

		this.el.append(...lines.map((l) => this.#line(l)));

		while (this.el.childElementCount > MAX_LINES) this.el.firstElementChild.remove();

		if (stick) this.el.scrollTop = this.el.scrollHeight;
	}

	#line({ ts, text, kind }) {
		return h("div", { class: `ln ${kind || "out"}` },
			h("span", { class: "t" }, ts),
			h("span", { class: "m" }, text || " "),
		);
	}
}
