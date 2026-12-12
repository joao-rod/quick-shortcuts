import { $ } from "../dom.js";

const stack = [];

export class Drawer {
	constructor(el) {
		this.el = el;
		this.scrim = $("#scrim");
		this.onClose = null;
	}

	get isOpen() {
		return this.el.classList.contains("open");
	}

	open() {
		if (this.isOpen) return;

		this.el.classList.add("open");
		this.scrim.classList.add("open");
		this.scrim.onclick = () => Drawer.closeTop();
		stack.push(this);
	}

	close() {
		if (!this.isOpen) return;

		this.el.classList.remove("open");
		stack.splice(stack.indexOf(this), 1);

		if (!stack.length) this.scrim.classList.remove("open");

		this.onClose?.();
	}

	static closeTop() {
		const top = stack.at(-1);

		if (!top) return false;

		top.close();

		return true;
	}
}
