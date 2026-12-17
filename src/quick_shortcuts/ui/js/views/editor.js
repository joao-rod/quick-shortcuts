import { backend } from "../backend.js";
import { Drawer } from "../components/drawer.js";
import { confirmDialog, toast } from "../components/feedback.js";
import { $, $$, h, svg } from "../dom.js";
import { PALETTE, SHORTCUT_ICONS, iconTile } from "../icons.js";

const TEXT_FIELDS = ["name", "description", "workdir", "web_url", "start_cmd", "stop_cmd", "status_cmd", "logs_cmd"];

export class EditorView {
	constructor(state, { onSaved, onDeleted }) {
		this.state = state;
		this.onSaved = onSaved;
		this.onDeleted = onDeleted;
		this.drawer = new Drawer($("#editor"));
		this.drawer.onClose = () => backend.cancel_edit();
		this.form = $("#editor-form");
		this.picker = $("#icon-picker");
		this.id = null;
		this.icon = {};

		$$("[data-close]", this.drawer.el).forEach((b) => (b.onclick = () => this.drawer.close()));
		$("#editor-save").onclick = () => this.save();
		$("#editor-delete").onclick = () => this.#delete();
		$("#f-workdir-pick").onclick = () => this.#pickFolder();

		this.form.onsubmit = (e) => { e.preventDefault(); this.save(); };
		this.form.addEventListener("input", (e) => this.#clearError(e.target.name));
	}

	get isOpen() {
		return this.drawer.isOpen;
	}

	openNew() {
		const used = this.state.shortcuts.length;

		this.#open(null, {
			name: "", description: "", workdir: "", web_url: "",
			start_cmd: this.state.defaults.start_cmd,
			stop_cmd: this.state.defaults.stop_cmd,
			status_cmd: "", logs_cmd: "",
			open_in_vscode: false,
			icon: {
				kind: "builtin",
				name: "box",
				color: PALETTE[used % PALETTE.length],
				file: null,
				src: null
			},
		});
	}

	openEdit(id) {
		const item = this.state.get(id);

		if (item) this.#open(id, structuredClone(item));
	}

	async save() {
		const data = { id: this.id || "", icon: this.#iconPayload() };

		for (const name of TEXT_FIELDS) data[name] = this.form.elements[name].value;
		data.open_in_vscode = this.form.elements.open_in_vscode.checked;

		const btn = $("#editor-save");
		btn.disabled = true;

		try {
			const res = await backend.save_shortcut(data);

			if (!res.ok) return this.#showErrors(res.errors);

			this.drawer.close();
			this.onSaved(res.shortcut, !this.id);
		} finally {
			btn.disabled = false;
		}
	}

	#open(id, data) {
		this.id = id;
		this.icon = { ...data.icon };

		$("#editor-title").textContent = id ? "Editar atalho" : "Novo atalho";
		$("#editor-delete").hidden = !id;

		for (const name of TEXT_FIELDS) this.form.elements[name].value = data[name] ?? "";
		this.form.elements.open_in_vscode.checked = !!data.open_in_vscode;

		this.form.elements.status_cmd.placeholder = this.state.defaults.status_cmd;
		this.form.elements.logs_cmd.placeholder = this.state.defaults.logs_cmd;

		$$(".field.invalid", this.form).forEach((f) => f.classList.remove("invalid"));

		this.#renderPicker();
		this.form.scrollTop = 0;
		this.drawer.open();

		setTimeout(() => this.form.elements.name.focus(), 220);
	}

	#iconPayload() {
		const { kind, name, color, file } = this.icon;

		return { kind, name, color, file: kind === "image" ? file : null };
	}

	#renderPicker() {
		const icon = this.icon;
		const isImage = icon.kind === "image" && icon.src;

		this.picker.classList.toggle("is-image", !!isImage);
		this.picker.style.setProperty("--c", icon.color);

		const grid = h("div", { class: "icon-grid" },
			Object.entries(SHORTCUT_ICONS).map(([name, def]) =>
				h("button", {
					type: "button", title: def.label,
					class: `icon-opt ${!isImage && icon.name === name ? "sel" : ""}`,
					onclick: () => this.#setIcon({ kind: "builtin", name }),
				}, svg(def.svg)),
			),
		);

		const swatches = h("div", { class: "swatches" },
			PALETTE.map((color) => {
				const b = h("button", {
					type: "button", title: color,
					class: `swatch ${!isImage && icon.color === color ? "sel" : ""}`,
					onclick: () => this.#setIcon({ kind: "builtin", color }),
				});
				b.style.setProperty("--c", color);
				return b;
			}),
		);

		const imageActions = h("div", { class: "image-actions" },
			h(
				"button",
				{ type: "button", class: "btn sm", onclick: () => this.#pickImage() },
				isImage ? "Trocar imagem…" : "Usar imagem…"
			),
			isImage ? h("button", { type: "button", class: "btn sm ghost", onclick: () => this.#setIcon({ kind: "builtin" }) }, "Remover imagem") : null,
		);

		this.picker.replaceChildren(
			h("div", { class: "preview" }, iconTile(icon, "lg")),
			h("div", {}, grid, swatches, imageActions),
		);
	}

	#setIcon(patch) {
		Object.assign(this.icon, patch);
		this.#clearError("icon");
		this.#renderPicker();
	}

	async #pickImage() {
		const res = await backend.pick_image();

		if (!res) return;
		if (res.error) return toast(res.error, "err");

		this.#setIcon({ kind: "image", file: res.file, src: res.src });
	}

	async #pickFolder() {
		const input = this.form.elements.workdir;
		const res = await backend.pick_folder(input.value);

		if (!res) return;
		if (res.error) return toast(res.error, "err");

		const path = res.path;
		input.value = path;
		this.#clearError("workdir");

		if (!this.form.elements.name.value.trim()) {
			this.form.elements.name.value = path.split("/").filter(Boolean).pop() || "";
		}
	}

	async #delete() {
		const item = this.state.get(this.id);

		if (!item) return;

		const ok = await confirmDialog({
			title: `Excluir “${item.name}”?`,
			message: "O atalho e sua imagem serão removidos. Nada é alterado no projeto nem nos containers.",
			confirmLabel: "Excluir",
			danger: true,
		});

		if (!ok) return;

		const res = await backend.delete_shortcut(this.id);

		if (!res.ok) return toast(res.error || "Não foi possível excluir.", "err");

		this.drawer.close();
		this.onDeleted(this.id);
	}

	#showErrors(errors) {
		let first = null;

		for (const [name, msg] of Object.entries(errors)) {
			const field = $(`[data-field="${name}"]`, this.form);
			if (!field) continue;
			field.classList.add("invalid");
			field.querySelector(".err").textContent = msg;
			first ??= field;
		}

		first?.scrollIntoView({ block: "center", behavior: "smooth" });
	}

	#clearError(name) {
		$(`[data-field="${name}"]`, this.form)?.classList.remove("invalid");
	}
}
