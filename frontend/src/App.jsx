import "./App.css";
import { useState, useEffect } from "react";
import { apiFetch } from "./api";
import Auth from "./Auth";
import NotebookPage from "./NotebookPage";

export default function App() {
  const [user, setUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);

  const [lists, setLists] = useState([]);
  const [selectedList, setSelectedList] = useState(null);
  const [newListName, setNewListName] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const [bannerError, setBannerError] = useState("");

  const handleLogoutState = () => {
    setUser(null);
    setLists([]);
    setSelectedList(null);
    setMenuOpen(false);
  };

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setCheckingAuth(false);
      return;
    }

    apiFetch("/auth/me", {}, handleLogoutState)
      .then(userData => setUser(userData))
      .catch(() => {})
      .finally(() => setCheckingAuth(false));
  }, []);

  useEffect(() => {
    if (!user) return;
    apiFetch("/lists", {}, handleLogoutState)
      .then(data => {
        setLists(data);
        if (data.length > 0 && !selectedList) {
          openList(data[0].id);
        }
      })
      .catch(err => setBannerError(err.message));
  }, [user]);

  async function openList(listId) {
    try {
      setBannerError("");
      const detail = await apiFetch(`/lists/${listId}`, {}, handleLogoutState);
      setSelectedList(detail);
      setMenuOpen(false);
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleCreateList(e) {
    e.preventDefault();
    if (!newListName.trim()) return;

    try {
      setBannerError("");
      const created = await apiFetch(
        "/lists",
        { method: "POST", body: JSON.stringify({ name: newListName.trim() }) },
        handleLogoutState
      );

      setLists(prev => [...prev, created]);
      setSelectedList(created);
      setNewListName("");
      setMenuOpen(false);
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleRenameList(newName) {
    try {
      setBannerError("");
      const updated = await apiFetch(
        `/lists/${selectedList.id}`,
        { method: "PATCH", body: JSON.stringify({ name: newName }) },
        handleLogoutState
      );

      setSelectedList(updated);
      setLists(prev => prev.map(l => (l.id === updated.id ? updated : l)));
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleDeleteList(e, listId) {
    e.stopPropagation();
    if (!window.confirm("Are you sure you want to delete this list?")) return;

    try {
      setBannerError("");
      await apiFetch(`/lists/${listId}`, { method: "DELETE" }, handleLogoutState);
      setLists(prev => prev.filter(l => l.id !== listId));
      if (selectedList?.id === listId) setSelectedList(null);
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleAddItem(text) {
    try {
      setBannerError("");
      const createdItem = await apiFetch(
        `/lists/${selectedList.id}/items`,
        { method: "POST", body: JSON.stringify({ text }) },
        handleLogoutState
      );

      setSelectedList(prev => ({
        ...prev,
        open_count: prev.open_count + 1,
        total_count: prev.total_count + 1,
        items: [...prev.items, createdItem],
      }));
      setLists(prev =>
        prev.map(l =>
          l.id === selectedList.id
            ? { ...l, open_count: l.open_count + 1, total_count: l.total_count + 1 }
            : l
        )
      );
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleToggleItem(item) {
    try {
      setBannerError("");
      const updatedItem = await apiFetch(
        `/items/${item.id}`,
        { method: "PATCH", body: JSON.stringify({ done: !item.done }) },
        handleLogoutState
      );

      const delta = updatedItem.done ? -1 : 1;
      setSelectedList(prev => ({
        ...prev,
        open_count: prev.open_count + delta,
        items: prev.items.map(i => (i.id === item.id ? updatedItem : i)),
      }));
      setLists(prev =>
        prev.map(l =>
          l.id === selectedList.id
            ? { ...l, open_count: l.open_count + delta }
            : l
        )
      );
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleSaveEditItem(itemId, newText) {
    try {
      setBannerError("");
      const updatedItem = await apiFetch(
        `/items/${itemId}`,
        { method: "PATCH", body: JSON.stringify({ text: newText }) },
        handleLogoutState
      );

      setSelectedList(prev => ({
        ...prev,
        items: prev.items.map(i => (i.id === itemId ? updatedItem : i)),
      }));
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleDeleteItem(item) {
    try {
      setBannerError("");
      await apiFetch(`/items/${item.id}`, { method: "DELETE" }, handleLogoutState);

      const openDelta = item.done ? 0 : -1;
      setSelectedList(prev => ({
        ...prev,
        open_count: prev.open_count + openDelta,
        total_count: prev.total_count - 1,
        items: prev.items.filter(i => i.id !== item.id),
      }));
      setLists(prev =>
        prev.map(l =>
          l.id === selectedList.id
            ? {
                ...l,
                total_count: l.total_count - 1,
                open_count: l.open_count + openDelta,
              }
            : l
        )
      );
    } catch (err) {
      setBannerError(err.message);
    }
  }

  async function handleLogout() {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } finally {
      localStorage.removeItem("access_token");
      handleLogoutState();
    }
  }

  if (checkingAuth) return <p className="loading-text">Opening your notebook...</p>;
  if (!user) return <Auth onAuthSuccess={setUser} />;

  return (
    <div className="page-wrapper">
      <div className="app-layout">
        <header>
          <div className="user-badge">
            <span>📖 {user.email}</span>
          </div>

          <div className="header-actions">
            <button className="logout-btn" onClick={handleLogout}>
              Log Out
            </button>
            <button
              className="hamburger-btn"
              onClick={() => setMenuOpen(prev => !prev)}
              aria-label="Toggle Lists Menu"
            >
              {menuOpen ? "✕" : "☰ Lists"}
            </button>
          </div>
        </header>

        {bannerError && (
          <div className="banner-error">
            <span>⚠️ {bannerError}</span>
            <button onClick={() => setBannerError("")}>✕</button>
          </div>
        )}

        {menuOpen && (
          <div className="drawer-backdrop" onClick={() => setMenuOpen(false)} />
        )}

        <aside className={`right-drawer ${menuOpen ? "open" : ""}`}>
          <div className="drawer-header">
            <h3>My Lists</h3>
            <button className="close-drawer" onClick={() => setMenuOpen(false)}>
              ✕
            </button>
          </div>

          <form onSubmit={handleCreateList} className="new-list-form">
            <input
              placeholder="New list name..."
              value={newListName}
              onChange={e => setNewListName(e.target.value)}
            />
            <button type="submit" title="Create list">+</button>
          </form>

          <ul>
            {lists.map(list => (
              <li
                key={list.id}
                className={selectedList?.id === list.id ? "active" : ""}
                onClick={() => openList(list.id)}
              >
                <span>
                  {list.name} ({list.open_count}/{list.total_count})
                </span>
                <button
                  type="button"
                  onClick={e => handleDeleteList(e, list.id)}
                  title="Delete list"
                >
                  🗑️
                </button>
              </li>
            ))}
          </ul>
        </aside>

        <main>
          <NotebookPage
            selectedList={selectedList}
            onOpenDrawer={() => setMenuOpen(true)}
            onRenameList={handleRenameList}
            onAddItem={handleAddItem}
            onToggleItem={handleToggleItem}
            onSaveEditItem={handleSaveEditItem}
            onDeleteItem={handleDeleteItem}
          />
        </main>
      </div>
    </div>
  );
}
