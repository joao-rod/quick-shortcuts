import { h, svg } from "./dom.js";

const stroke = (paths, width = 1.8) =>
	`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round">${paths}</svg>`;

export const SHORTCUT_ICONS = {
	box: {
		label: "Contêiner",
		svg: stroke('<path d="M21 7.5 12 3 3 7.5v9L12 21l9-4.5z"/><path d="m3 7.5 9 4.5 9-4.5M12 12v9"/>')
	},
	mail: {
		label: "E-mail",
		svg: stroke('<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/>')
	},
	database: {
		label: "Banco de dados",
		svg: stroke('<ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13"/><path d="M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8"/>')
	},
	server: {
		label: "Servidor",
		svg: stroke('<rect x="3.5" y="4" width="17" height="7" rx="2"/><rect x="3.5" y="13" width="17" height="7" rx="2"/><path d="M7.5 7.5h.01M7.5 16.5h.01"/>', 2)
	},
	globe: {
		label: "Web",
		svg: stroke('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/>')
	},
	bolt: {
		label: "Cache",
		svg: stroke('<path d="M13 2 4.5 13.5H12L11 22l8.5-11.5H12z"/>')
	},
	layers: {
		label: "Fila",
		svg: stroke('<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 12.5 9 5 9-5"/><path d="m3 17 9 5 9-5"/>')
	},
	inbox: {
		label: "Mensageria",
		svg: stroke('<path d="M3 13h5l1.5 3h5L16 13h5"/><path d="M5.5 5h13L21 13v6H3v-6z"/>')
	},
	search: {
		label: "Busca",
		svg: stroke('<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>')
	},
	chart: {
		label: "Métricas",
		svg: stroke('<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>')
	},
	lock: {
		label: "Segurança",
		svg: stroke('<rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>')
	},
	terminal: {
		label: "Terminal",
		svg: stroke('<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="m7 9 3 3-3 3M13 15h4"/>')
	},
	code: {
		label: "Código",
		svg: stroke('<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>')
	},
	cloud: {
		label: "Nuvem",
		svg: stroke('<path d="M7 18.5a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 18 8.5a4 4 0 0 1 .5 10z"/>')
	},
	cpu: {
		label: "Processamento",
		svg: stroke('<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 2.5V6M15 2.5V6M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>')
	},
	flask: {
		label: "Testes",
		svg: stroke('<path d="M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3"/><path d="M7 15h10"/>')
	},
};

export const PALETTE = [
	"#3ddc97", "#4fd1e0", "#7aa2ff", "#b48cff", "#ff7eb6",
	"#ff6b6b", "#ff9f5a", "#ffcf5a", "#9aa3ae",
];

export const UI = {
	play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.8v14.4a1 1 0 0 0 1.5.86l11.9-7.2a1 1 0 0 0 0-1.72L8.5 3.94A1 1 0 0 0 7 4.8Z"/></svg>',
	stop: '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="5.5" y="5.5" width="13" height="13" rx="2.5"/></svg>',
	logs: stroke('<path d="M5 6h14M5 12h14M5 18h9"/>'),
	external: stroke('<path d="M14 4h6v6M20 4l-9 9M18 14v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4"/>'),
	back: stroke('<path d="M15 5l-7 7 7 7"/>', 2),
	edit: stroke('<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>'),
	settings: stroke('<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>'),
	chevron: stroke('<path d="m6 9 6 6 6-6"/>', 2),
	plus: stroke('<path d="M12 5v14M5 12h14"/>', 2),
	close: stroke('<path d="M6 6l12 12M18 6 6 18"/>', 2),
	vscode: stroke('<path d="M17 3 7.5 12 17 21l3.5-1.7V4.7z"/><path d="M17 3v18M17 16.5 5 7.5 3.5 9l13.5 12M17 7.5 5 16.5 3.5 15"/>'),
	folder: stroke('<path d="M3.5 7.5A2 2 0 0 1 5.5 5.5h4l2 2.5h7a2 2 0 0 1 2 2v7.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>'),
};

export const uiIcon = (name) => svg(UI[name]);

export function iconTile(icon = {}, size = "") {
	const cls = `tile ${size}`.trim();

	if (icon.kind === "image" && icon.src) {
		return h("span", { class: `${cls} image` }, h("img", { src: icon.src, alt: "" }));
	}

	const def = SHORTCUT_ICONS[icon.name] || SHORTCUT_ICONS.box;
	const tile = h("span", { class: cls }, svg(def.svg));
	tile.style.setProperty("--c", icon.color || PALETTE[0]);

	return tile;
}
