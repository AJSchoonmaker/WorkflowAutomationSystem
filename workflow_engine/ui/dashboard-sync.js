// Explicit snapshot transfer; browser data is never silently overwritten.
document.addEventListener("DOMContentLoaded", () => {
    const panel = document.createElement("div");
    const status = document.createElement("span");
    for (const [label, method] of [["Save snapshot to SQLite", "PUT"], ["Load SQLite snapshot", "GET"]]) {
        const button = document.createElement("button");
        button.textContent = label;
        panel.append(button);
        button.addEventListener("click", async () => {
            if (!AppState.gridCells.length) { status.textContent = " Wait for map."; return; }
            if (!confirm(method === "PUT" ? "Replace server demo snapshot?" : "Replace browser complaints with server snapshot?")) return;
            try {
                const records = AppState.gridCells.flatMap(cell => cell.userComplaints.map(r => ({...r, cellId:cell.id})));
                const response = await fetch("/api/dashboard", method === "PUT" ? {method, headers:{"Content-Type":"application/json"}, body:JSON.stringify(records)} : {});
                if (!response.ok) throw Error("HTTP " + response.status);
                const data = await response.json();
                if (method === "GET") {
                    if (!data.every(r => AppState.gridCells.some(c => c.id === r.cellId))) throw Error("Snapshot grid mismatch");
                    AppState.gridCells.forEach(c => c.userComplaints = []);
                    AppState.savedComplaints = data;
                    applySavedComplaintsToGrid();
                    refreshAll();
                }
                status.textContent = " Snapshot " + (method === "PUT" ? "saved." : "loaded.");
            } catch (e) { status.textContent = " Snapshot failed: " + e.message; }
        });
    }
    panel.append(status);
    document.body.prepend(panel);
});
