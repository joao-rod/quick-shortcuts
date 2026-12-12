export const STATUS_LABELS = {
	running: "Rodando",
	stopped: "Parado",
	busy: "Executando…",
	unknown: "Desconhecido",
};

export class State extends EventTarget {
	constructor() {
		super();
		this.app = {};
		this.defaults = {};
		this.settings = {};
		this.shortcuts = [];
	}

	load(boot) {
		this.app = boot.app;
		this.defaults = boot.defaults;
		this.settings = boot.settings;
		this.setShortcuts(boot.shortcuts);
	}

	setShortcuts(list) {
		this.shortcuts = list;
		this.#emit({ type: "catalog" });
	}

	get(id) {
		return this.shortcuts.find((s) => s.id === id);
	}

	patch(id, values) {
		const item = this.get(id);
		if (!item) return;
		Object.assign(item, values);
		this.#emit({ type: "item", id });
	}

	displayStatus(item) {
		return item.busy ? "busy" : item.status || "unknown";
	}

	get runningCount() {
		return this.shortcuts.filter((s) => s.status === "running").length;
	}

	#emit(detail) {
		this.dispatchEvent(new CustomEvent("change", { detail }));
	}
}
