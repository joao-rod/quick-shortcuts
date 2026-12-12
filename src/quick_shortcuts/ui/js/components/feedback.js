import { $, h } from "../dom.js";

let openDialog = null;

export function confirmDialog({ title, message, confirmLabel = "Confirmar", danger = false }) {
	return new Promise((resolve) => {
		const close = (result) => {
			wrap.remove();
			openDialog = null;
			resolve(result);
		};

		const ok = h("button", {
			class: `btn md ${danger ? "danger" : "primary"}`,
			onclick: () => close(true)
		}, confirmLabel);

		const wrap = h("div", { class: "dialog-wrap", onclick: (e) => e.target === wrap && close(false) },
			h("div", { class: "dialog", role: "dialog" },
				h("h3", {}, title),
				h("p", {}, message),
				h("div", { class: "btns" },
					h("button", { class: "btn md ghost", onclick: () => close(false) }, "Cancelar"),
					ok,
				),
			),
		);

		openDialog = { close };
		document.body.append(wrap);
		ok.focus();
	});
}

export function dismissDialog() {
	if (!openDialog) return false;

	openDialog.close(false);

	return true;
}

export function toast(message, kind = "") {
	const el = h("div", { class: `toast ${kind}`.trim() }, message);

	$("#toasts").append(el);
	setTimeout(() => el.remove(), 3800);
}
