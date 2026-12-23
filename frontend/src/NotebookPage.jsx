import { useState } from "react";

export default function NotebookPage({
  selectedList,
  onOpenDrawer,
  onRenameList,
  onAddItem,
  onToggleItem,
  onSaveEditItem,
  onDeleteItem,
}) {
  const [newItemText, setNewItemText] = useState("");
  const [filter, setFilter] = useState("all");
  const [isRenamingList, setIsRenamingList] = useState(false);
  const [renameText, setRenameText] = useState("");
  const [editingItemId, setEditingItemId] = useState(null);
  const [editItemText, setEditItemText] = useState("");

  if (!selectedList) {
    return (
      <section className="notebook-page">
        <div className="empty-state">
          <p>No list open yet!</p>
          <button onClick={onOpenDrawer}>Open My Lists (☰)</button>
        </div>
      </section>
    );
  }

  const visibleItems = selectedList.items.filter(item => {
    if (filter === "open") return !item.done;
    if (filter === "done") return item.done;
    return true;
  });

  function handleRenameSubmit(e) {
    e.preventDefault();
    if (!renameText.trim()) return;
    onRenameList(renameText.trim());
    setIsRenamingList(false);
  }

  function handleAddSubmit(e) {
    e.preventDefault();
    if (!newItemText.trim()) return;
    onAddItem(newItemText.trim());
    setNewItemText("");
  }

  function handleEditSubmit(e, itemId) {
    e.preventDefault();
    if (!editItemText.trim()) return;
    onSaveEditItem(itemId, editItemText.trim());
    setEditingItemId(null);
  }

  return (
    <section className="notebook-page">
      <div className="list-header">
        {isRenamingList ? (
          <form onSubmit={handleRenameSubmit} className="inline-rename-form">
            <input
              value={renameText}
              onChange={e => setRenameText(e.target.value)}
              autoFocus
            />
            <button type="submit">Save</button>
            <button
              type="button"
              className="cancel-btn"
              onClick={() => setIsRenamingList(false)}
            >
              Cancel
            </button>
          </form>
        ) : (
          <>
            <div className="title-group">
              <h2>{selectedList.name}</h2>
              <span className="count-pill">
                {selectedList.open_count} open / {selectedList.total_count} total
              </span>
            </div>
            <button
              type="button"
              onClick={() => {
                setRenameText(selectedList.name);
                setIsRenamingList(true);
              }}
            >
              ✎ Rename
            </button>
          </>
        )}
      </div>

      <div className="filter-tabs">
        <button
          type="button"
          className={filter === "all" ? "active" : ""}
          onClick={() => setFilter("all")}
        >
          All ({selectedList.total_count})
        </button>
        <button
          type="button"
          className={filter === "open" ? "active" : ""}
          onClick={() => setFilter("open")}
        >
          Open ({selectedList.open_count})
        </button>
        <button
          type="button"
          className={filter === "done" ? "active" : ""}
          onClick={() => setFilter("done")}
        >
          Done ({selectedList.total_count - selectedList.open_count})
        </button>
      </div>

      <form onSubmit={handleAddSubmit} className="add-item-form">
        <input
          placeholder="Write a new task on the line..."
          value={newItemText}
          onChange={e => setNewItemText(e.target.value)}
        />
        <button type="submit">Add</button>
      </form>

      <ul>
        {visibleItems.map(item => (
          <li key={item.id}>
            {editingItemId === item.id ? (
              <form
                onSubmit={e => handleEditSubmit(e, item.id)}
                className="inline-edit-form"
              >
                <input
                  value={editItemText}
                  onChange={e => setEditItemText(e.target.value)}
                  autoFocus
                />
                <button type="submit">Save</button>
                <button
                  type="button"
                  className="cancel-btn"
                  onClick={() => setEditingItemId(null)}
                >
                  Cancel
                </button>
              </form>
            ) : (
              <>
                <input
                  type="checkbox"
                  checked={item.done}
                  onChange={() => onToggleItem(item)}
                />
                <span
                  style={{
                    textDecoration: item.done ? "line-through" : "none",
                    opacity: item.done ? 0.6 : 1,
                  }}
                >
                  {item.text}
                </span>
                <div className="item-actions">
                  <button
                    type="button"
                    onClick={() => {
                      setEditingItemId(item.id);
                      setEditItemText(item.text);
                    }}
                  >
                    Edit
                  </button>
                  <button type="button" onClick={() => onDeleteItem(item)}>
                    Del
                  </button>
                </div>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
