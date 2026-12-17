import streamlit as st
from components.styles import render_header, render_kpi_card
from database.shortlist_db import get_shortlist, update_shortlist_item, remove_from_shortlist


def render():
    render_header(
        "SCOUTING / SHORTLISTS",
        "My Scouting Shortlist",
        "Track, evaluate, and organize potential recruitment targets (persisted in SQLite).",
    )

    df = get_shortlist()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Shortlisted", len(df), "Saved targets")
    with c2:
        render_kpi_card("High Priority", int((df["priority"] == "High").sum()) if not df.empty else 0, "Immediate focus")
    with c3:
        render_kpi_card("Under Review", int((df["status"] == "Under Review").sum()) if not df.empty else 0, "Active scouting")
    with c4:
        render_kpi_card("Shortlisted", int((df["status"] == "Shortlisted").sum()) if not df.empty else 0, "Approved")

    if df.empty:
        st.info("Your shortlist is empty. Add players from Player Discovery, Player Profiles, or Similar Players.")
        return

    st.dataframe(df[["player_name", "team_name", "position", "priority", "status", "added_date", "notes"]], use_container_width=True, hide_index=True)

    st.download_button(
        "Export Shortlist to CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="scoutiq_shortlist.csv",
        mime="text/csv",
    )

    st.subheader("Manage Target")
    target = st.selectbox("Select player", df["player_name"].tolist())
    row = df[df["player_name"] == target].iloc[0]

    e1, e2 = st.columns(2)
    priorities = ["High", "Medium", "Low"]
    statuses = ["Watchlist", "Under Review", "Shortlisted", "Rejected"]
    new_prio = e1.selectbox("Priority", priorities, index=priorities.index(row["priority"]))
    new_stat = e2.selectbox("Status", statuses, index=statuses.index(row["status"]))
    new_notes = st.text_area("Scouting Notes", value=row["notes"] or "")

    b1, b2 = st.columns(2)
    if b1.button("Save Changes", type="primary", use_container_width=True):
        update_shortlist_item(target, new_prio, new_stat, new_notes)
        st.toast(f"Updated {target}", icon="✅")
        st.rerun()
    if b2.button("Remove from Shortlist", use_container_width=True):
        remove_from_shortlist(target)
        st.toast(f"Removed {target}", icon="🗑️")
        st.rerun()
