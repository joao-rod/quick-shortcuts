import { backend } from "../backend.js";
import { ConsoleView } from "../components/console.js";
import { toast } from "../components/feedback.js";
import { Menu } from "../components/menu.js";
import { $, $$ } from "../dom.js";
import { iconTile } from "../icons.js";
import { STATUS_LABELS } from "../state.js";

export class DetailView {
	constructor(state, { onBack, onEdit }) {
		this.state = state;
		this.id = null;
		this.el = $("#detail");
		this.console = new ConsoleView($("#detail-out"));

		$("#detail-back").onclick = onBack;
		$("#detail-edit").onclick = () => onEdit(this.id);

		for (const btn of $$("[data-action]", this.el)) {
			btn.onclick = () => this.#run(btn.dataset.action);
		}

		this.openMenu = new Menu($("#detail-open"), $("#detail-open-menu"));
		$("#open-browser").onclick = () => backend.open_url(this.id);
		$("#open-folder").onclick = () => this.#openWith("open_folder");
		$("#open-vscode").onclick = () => this.#openWith("open_vscode");
		$("#detail-cancel").onclick = () => backend.cancel(this.id);
		$("#detail-clear").onclick = () => {
			backend.clear_output(this.id);
			this.console.clear();
		};
	}

	async show(id) {
		this.id = id;
		this.openMenu.close();
		this.render();
		this.console.render(await backend.get_output(id));
	}

	render() {
		const item = this.state.get(this.id);
		if (!item) return;
		$("#detail-icon").replaceChildren(iconTile(item.icon));
		$("#detail-name").textContent = item.name;
		$("#detail-name").title = item.description || "";
		$("#detail-path").textContent = item.description ? `${item.description} · ${item.workdir}` : item.workdir;
		$("#detail-path").title = item.workdir;

		const s = this.state.displayStatus(item);
		const pill = $("#detail-status");
		pill.dataset.s = s;
		pill.querySelector(".label").textContent = STATUS_LABELS[s];

		$("[data-action=start]", this.el).disabled = item.busy || item.status === "running";
		$("[data-action=stop]", this.el).disabled = item.busy || item.status === "stopped";
		$("[data-action=logs]", this.el).disabled = item.busy;
		$("#open-browser").hidden = !item.web_url;
		$("#open-vscode").hidden = !item.open_in_vscode;
		$("#detail-cancel").hidden = !item.busy;
		$("#detail-running").textContent = item.busy && item.label ? `· ${item.label}` : "";
	}

	appendOutput(lines) {
		this.console.append(lines);
	}

	async #openWith(method) {
		const res = await backend[method](this.id);
		if (!res.ok) toast(res.error, "err");
	}

	async #run(action) {
		const started = await backend.run(this.id, action);
		if (!started) toast("Já existe um comando em execução neste atalho.", "err");
	}
}
