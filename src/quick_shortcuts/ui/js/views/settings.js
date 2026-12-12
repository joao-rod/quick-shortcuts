import { backend } from "../backend.js";
import { Drawer } from "../components/drawer.js";
import { $, $$, h } from "../dom.js";

const LAUNCHER = {
	missing: { desc: "Não instalado", btns: [["Adicionar", "primary", "launcher_install"]] },
	installed: { desc: null, btns: [["Remover", "danger", "launcher_uninstall"]] },
	outdated: {
		desc: "Aponta para outro ambiente — atualize",
		btns: [["Remover", "danger", "launcher_uninstall"], ["Atualizar", "primary", "launcher_install"]],
	},
};

export class SettingsView {
	constructor(state) {
		this.state = state;
		this.drawer = new Drawer($("#settings"));

		$$("[data-close]", this.drawer.el).forEach((b) => (b.onclick = () => this.drawer.close()));
		$("#s-close-to-tray").onchange = (e) => this.#saveTray(e.target.checked);
	}

	async open() {
		const settings = this.state.settings;

		$("#tray-toggle").hidden = !settings.has_tray;
		$("#s-close-to-tray").checked = settings.close_to_tray;
		$("#catalog-path").textContent = settings.catalog_path;

		this.drawer.open();
		this.#renderLauncher(await backend.launcher_info());
	}

	async #saveTray(value) {
		this.state.settings = await backend.save_settings({ close_to_tray: value });
	}

	#renderLauncher(info) {
		const cfg = LAUNCHER[info.status];

		$("#launcher-card").dataset.s = info.status;
		$("#launcher-desc").replaceChildren(cfg.desc ?? h("code", { title: info.path }, info.path));
		$("#launcher-btns").replaceChildren(
			...cfg.btns.map(([label, cls, method]) =>
				h("button", {
					type: "button",
					class: `btn sm ${cls}`,
					onclick: async (e) => {
						$$("#launcher-btns button").forEach((b) => (b.disabled = true));
						this.#renderLauncher(await backend[method]());
					},
				}, label),
			),
		);
	}
}
