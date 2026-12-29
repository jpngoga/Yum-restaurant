import { Plus, CalendarDays } from "lucide-react";
import "./WelcomeBanner.css";

export default function WelcomeBanner({ onNewOrder, currentUser }) {
  const user =
    currentUser ??
    (() => {
      try {
        return JSON.parse(localStorage.getItem("user") || "null");
      } catch {
        return null;
      }
    })();

  const displayName =
    user?.first_name || user?.username || user?.email || "Guest";

  const isAdmin =
    String(user?.role || "").toUpperCase() === "ADMIN" ||
    Boolean(user?.is_staff || user?.is_superuser);

  return (
    <section className="welcome-banner">
      <div className="welcome-content">
        <span className="welcome-label">
          {isAdmin ? "RESTAURANT OVERVIEW" : "CUSTOMER PORTAL"}
        </span>
        <h2>Welcome back, {displayName}!</h2>
        <p>
          {isAdmin
            ? "Here's what's happening with your restaurant today. Manage your operations from one place."
            : "Browse the menu, add items to your cart, and track your orders in one place."}
        </p>

        {onNewOrder && (
          <button className="welcome-button" onClick={onNewOrder}>
            <Plus size={18} />
            New Order
          </button>
        )}
      </div>

      <div className="welcome-decoration">
        <div className="welcome-decoration-icon">
          <CalendarDays size={38} />
        </div>
        <span>{isAdmin ? "Manage your day" : "Order anytime"}</span>
      </div>
    </section>
  );
}
