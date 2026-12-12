// Acesso à API Python: backend.method(...) === window.pywebview.api.method(...)
export const backend = new Proxy({}, {
	get: (_, name) => (...args) => window.pywebview.api[name](...args),
});

export const whenReady = () =>
	new Promise((resolve) => {
		if (window.pywebview?.api?.ready) resolve();
		else window.addEventListener("pywebviewready", () => resolve(), { once: true });
	});
