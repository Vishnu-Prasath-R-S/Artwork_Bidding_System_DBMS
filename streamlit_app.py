# streamlit_app.py
import streamlit as st
import pandas as pd
import mysql.connector
from mysql.connector import Error
from mysql.connector import ProgrammingError, InterfaceError

# -------------------------
# Page config & CSS
# -------------------------
st.set_page_config(page_title="Art Bidding — Admin UI", layout="wide")

# Custom CSS: blue gradient + polished cards/buttons
st.markdown(
    """
    <style>
    :root {
      --bg1: #0f1724;
      --bg2: #0b2545;
      --card: rgba(255,255,255,0.03);
      --accent: #3b82f6;
      --accent2: #60a5fa;
      --text: #e6eef8;
      --muted: #9fb4d8;
    }
    html, body, [data-testid="stAppViewContainer"] {
      background: linear-gradient(180deg, #071129 0%, #0b2545 50%, #071129 100%);
      color: var(--text);
    }
    .stApp .css-18e3th9 { background: transparent; }
    .app-card { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)); 
                border-radius: 14px; padding: 18px; box-shadow: 0 6px 18px rgba(2,6,23,0.6); }
    .btn-primary { background: linear-gradient(90deg,var(--accent),var(--accent2)); color: white; border: none; padding: 8px 14px; border-radius:8px;}
    .muted { color: var(--muted); font-size:0.95rem; }
    h1,h2,h3 { color: var(--text); }
    .small-note { color: var(--muted); font-size:0.9rem; }
    .select-grid { display:flex; gap:8px; flex-wrap:wrap; }
    .select-item { padding:10px 14px; border-radius:10px; background: rgba(255,255,255,0.02); cursor:pointer; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

# -------------------------
# DB helpers (cached)
# -------------------------
@st.cache_resource
def get_conn():
    # <<< EDIT THESE CREDENTIALS to match your local MySQL setup >>>
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Vinith@2005",
        database="Art_Bidding",
        autocommit=False
    )

def run_query_fetch(query, params=None):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(query, params or ())
        rows = cur.fetchall()
        cols = cur.column_names if cur.description else []
        cur.close()
        # return DataFrame (empty shape if no rows)
        return pd.DataFrame(rows, columns=cols)
    except Exception as e:
        cur.close()
        raise

def run_query_commit(query, params=None):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(query, params or ())
        conn.commit()
        cur.close()
        return True, None
    except Error as e:
        conn.rollback()
        cur.close()
        return False, str(e)

def call_proc(proc_name, params=()):
    """
    Call a stored procedure by name using cursor.callproc.
    Returns (True, None) on success, (False, error-string) on failure.
    """
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.callproc(proc_name, params)
        conn.commit()
        cur.close()
        return True, None
    except Error as e:
        conn.rollback()
        cur.close()
        return False, str(e)

# If AppUser doesn't exist (Review-4 UI needs it), create it safely
def ensure_appuser_table():
    try:
        run_query_fetch("SELECT 1 FROM AppUser LIMIT 1")
    except Exception:
        # create AppUser table
        q = """
        CREATE TABLE IF NOT EXISTS AppUser (
          UserID INT PRIMARY KEY AUTO_INCREMENT,
          Username VARCHAR(100) UNIQUE NOT NULL,
          Password VARCHAR(255) NOT NULL,
          Role ENUM('admin','viewer','staff') NOT NULL DEFAULT 'viewer',
          CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        run_query_commit(q)

# -------------------------
# Top layout (header)
# -------------------------
st.markdown('<div class="app-card">', unsafe_allow_html=True)
col1, col2 = st.columns([3,2])
with col1:
    st.title("Art Bidding — Admin Console")
    st.markdown("<div class='small-note'>Review 4 UI — CRUD + Stored Procedures/Functions/Triggers + Queries</div>", unsafe_allow_html=True)
with col2:
    st.markdown("<div style='text-align:right'><span class='muted'>DB:</span> <strong>Art_Bidding</strong></div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

# -------------------------
# Sidebar nav
# -------------------------
st.sidebar.header("Navigation")
page = st.sidebar.selectbox("Choose page", [
    "Dashboard",
    "Tables (CRUD)",
    "Procedures/Functions/Triggers",
    "Queries (nested/join/agg)",
    "App Users (roles)",
    "Raw SQL (SELECT only)"
])

# -------------------------
# Dashboard
# -------------------------
if page == "Dashboard":
    st.header("Dashboard")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)

    # Ensure AppUser present
    ensure_appuser_table()

    # Show quick row counts
    tables = ["Buyer","Artist","Organiser","Artwork","Exhibition","Exhibition_Displays_Artwork","Bid","Artwork_Auction_Status","AuctionWinner","AppUser"]
    counts = {}
    for t in tables:
        try:
            dfc = run_query_fetch(f"SELECT COUNT(*) AS cnt FROM {t}")
            counts[t] = int(dfc['cnt'][0]) if not dfc.empty else 0
        except Exception:
            counts[t] = "N/A"
    cnt_df = pd.DataFrame.from_dict(counts, orient='index', columns=['Rows'])
    colA, colB = st.columns([1,2])
    with colA:
        st.subheader("Quick Stats")
        st.table(cnt_df)
    with colB:
        st.subheader("Operations")
        st.markdown("Use the **Tables (CRUD)** page for add/update/delete. Use **Procedures/Functions/Triggers** to test stored logic.")
        st.markdown("""
            **Tips for grading (take screenshots):**
            - Show `SELECT *` outputs for each table (5 rows)
            - Show trigger firing (error screenshot) and successful bids (successful messages)
            - Show stored procedure calls (successful outputs)
            """)
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Tables (CRUD)
# -------------------------
if page == "Tables (CRUD)":
    st.header("Tables — Create / Read / Update / Delete")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)

    # List of tables available in UI
    tables_list = ["Buyer","Artist","Organiser","Artwork","Exhibition","Exhibition_Displays_Artwork","Bid","Artwork_Auction_Status","AuctionWinner","AppUser"]
    tbl = st.selectbox("Select Table", tables_list)

    # View current table rows
    st.subheader(f"View: {tbl}")
    try:
        df = run_query_fetch(f"SELECT * FROM {tbl} LIMIT 500")
        st.dataframe(df)
    except Exception as e:
        st.error(f"Unable to read {tbl}: {e}")

    st.markdown("---")
    st.subheader("Create new row")

    # Create forms per table
    with st.form("create_form"):
        submitted = False
        if tbl == "Buyer":
            fname = st.text_input("Fname")
            mname = st.text_input("Mname (optional)")
            lname = st.text_input("Lname")
            contact = st.text_input("ContactNumber")
            submitted = st.form_submit_button("Create Buyer")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO Buyer(Fname,Mname,Lname,ContactNumber) VALUES (%s,%s,%s,%s)",
                    (fname, mname or None, lname, contact)
                )
                if ok:
                    st.success("Buyer created")
                    st.rerun()
                else:
                    st.error(err)

        elif tbl == "Artist":
            fname = st.text_input("Fname")
            mname = st.text_input("Mname (optional)")
            lname = st.text_input("Lname")
            bio = st.text_area("Bio")
            contact = st.text_input("ContactNumber")
            submitted = st.form_submit_button("Create Artist")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO Artist(Fname,Mname,Lname,Bio,ContactNumber) VALUES (%s,%s,%s,%s,%s)",
                    (fname, mname or None, lname, bio, contact)
                )
                if ok:
                    st.success("Artist created")
                    st.rerun()
                else:
                    st.error(err)

        elif tbl == "Organiser":
            name = st.text_input("Name")
            contactinfo = st.text_input("ContactInfo")
            submitted = st.form_submit_button("Create Organiser")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO Organiser(Name,ContactInfo) VALUES (%s,%s)",
                    (name, contactinfo)
                )
                if ok:
                    st.success("Organiser created"); st.rerun()
                else:
                    st.error(err)

        elif tbl == "Artwork":
            title = st.text_input("Title")
            medium = st.text_input("Medium")
            arttype = st.selectbox("ArtworkType", ["Painting","Sculpture","Digital","Other"])
            desc = st.text_area("Description")
            year = st.number_input("Year", min_value=1801, max_value=2025, value=2023)
            artistid = st.number_input("ArtistID", min_value=1, value=1)
            submitted = st.form_submit_button("Create Artwork")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO Artwork(Title,Medium,ArtworkType,Description,Year,ArtistID) VALUES (%s,%s,%s,%s,%s,%s)",
                    (title, medium, arttype, desc, int(year), int(artistid))
                )
                if ok:
                    st.success("Artwork created"); st.rerun()
                else:
                    st.error(err)

        elif tbl == "Exhibition":
            name = st.text_input("Name")
            start = st.date_input("StartDate")
            end = st.date_input("EndDate")
            city = st.text_input("City")
            state = st.text_input("State")
            country = st.text_input("Country", value="India")
            postal = st.text_input("PostalCode")
            street = st.text_input("Street")
            bno = st.text_input("BuildingNo")
            bname = st.text_input("BuildingName")
            orgid = st.number_input("OrganiserID", min_value=1, value=1)
            submitted = st.form_submit_button("Create Exhibition")
            if submitted:
                ok, err = run_query_commit(
                    """INSERT INTO Exhibition(Name,StartDate,EndDate,Location_City,Location_State,
                       Location_Country,Location_PostalCode,Location_Street,Location_BuildingNo,Location_BuildingName,OrganiserID)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (name, start, end, city, state, country, postal, street, bno, bname, int(orgid))
                )
                if ok: st.success("Exhibition created"); st.rerun()
                else: st.error(err)

        elif tbl == "Exhibition_Displays_Artwork":
            exid = st.number_input("ExhibitionID", min_value=1, value=1)
            artid = st.number_input("ArtworkID", min_value=1, value=1)
            year2 = st.number_input("Year", min_value=1801, max_value=2025, value=2024)
            startprice = st.number_input("StartPrice", min_value=1000.0, value=1000.0)
            submitted = st.form_submit_button("Create Display")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO Exhibition_Displays_Artwork(ExhibitionID,ArtworkID,Year,StartPrice) VALUES (%s,%s,%s,%s)",
                    (int(exid), int(artid), int(year2), float(startprice))
                )
                if ok: st.success("Display created"); st.rerun()
                else: st.error(err)

        elif tbl == "Bid":
            bidamount = st.number_input("BidAmount", min_value=0.01, value=1000.0)
            buyerid = st.number_input("BuyerID", min_value=1, value=1)
            artworkid = st.number_input("ArtworkID", min_value=1, value=1)
            submitted = st.form_submit_button("Create Bid (calls place_bid)")
            if submitted:
                ok, err = call_proc("place_bid", (int(buyerid), int(artworkid), float(bidamount)))
                if ok:
                    st.success("Bid placed (procedure called)."); st.rerun()
                else:
                    st.error(err)

        elif tbl == "Artwork_Auction_Status":
            artid = st.number_input("ArtworkID", min_value=1, value=1)
            hbid = st.number_input("HighestBid", min_value=0.0, value=0.0)
            bidder = st.number_input("HighestBidderID (nullable)", min_value=0, value=0)
            submitted = st.form_submit_button("Create/Upsert Auction Status")
            if submitted:
                # upsert pattern
                try:
                    if run_query_fetch("SELECT 1 FROM Artwork_Auction_Status WHERE ArtworkID=%s", (int(artid),)).empty:
                        ok, err = run_query_commit(
                            "INSERT INTO Artwork_Auction_Status(ArtworkID,HighestBid,HighestBidderID,LastBidTime) VALUES (%s,%s,%s,NULL)",
                            (int(artid), float(hbid), int(bidder) if bidder>0 else None)
                        )
                    else:
                        ok, err = run_query_commit(
                            "UPDATE Artwork_Auction_Status SET HighestBid=%s,HighestBidderID=%s WHERE ArtworkID=%s",
                            (float(hbid), int(bidder) if bidder>0 else None, int(artid))
                        )
                    if ok: st.success("Status upserted"); st.rerun()
                    else: st.error(err)
                except Exception as e:
                    st.error(e)

        elif tbl == "AuctionWinner":
            artid = st.number_input("ArtworkID", min_value=1, value=1)
            buyerid = st.number_input("BuyerID", min_value=1, value=1)
            amt = st.number_input("WinningAmount", min_value=0.0, value=1000.0)
            submitted = st.form_submit_button("Create Winner")
            if submitted:
                ok, err = run_query_commit(
                    "INSERT INTO AuctionWinner(ArtworkID,BuyerID,WinningAmount,ClosedAt) VALUES (%s,%s,%s,NOW())",
                    (int(artid), int(buyerid), float(amt))
                )
                if ok: st.success("Winner recorded"); st.rerun()
                else: st.error(err)

        elif tbl == "AppUser":
            ensure_appuser_table()
            uname = st.text_input("Username")
            pwd = st.text_input("Password", type="password")
            role = st.selectbox("Role", ["admin","viewer","staff"])
            submitted = st.form_submit_button("Create App User")
            if submitted:
                ok, err = run_query_commit("INSERT INTO AppUser(Username,Password,Role) VALUES (%s,%s,%s)", (uname, pwd, role))
                if ok:
                    st.success("AppUser created"); st.rerun()
                else:
                    st.error(err)

    st.markdown("---")
    st.subheader("Update / Delete by Primary Key")
    with st.form("upd_del"):
        pk_val = st.text_input("Primary key value (ID)")
        op = st.radio("Operation", ["Delete","Update"])
        if op == "Update":
            update_field = st.text_input("Field to update (one column, e.g. Fname)")
            update_val = st.text_input("New value")
        run_btn = st.form_submit_button("Execute")
        if run_btn:
            # map PK column
            pk_map = {
                "Buyer":"BuyerID","Artist":"ArtistID","Organiser":"OrganiserID","Artwork":"ArtworkID",
                "Exhibition":"ExhibitionID","Exhibition_Displays_Artwork":"ArtworkID","Bid":"BidID",
                "Artwork_Auction_Status":"ArtworkID","AuctionWinner":"WinnerID","AppUser":"UserID"
            }
            try:
                if op == "Delete":
                    pkcol = pk_map.get(tbl)
                    ok, err = run_query_commit(f"DELETE FROM {tbl} WHERE {pkcol}=%s", (int(pk_val),))
                    if ok: st.success("Deleted"); st.rerun()
                    else: st.error(err)
                else:
                    if not update_field:
                        st.error("Please specify a field to update")
                    else:
                        ok, err = run_query_commit(f"UPDATE {tbl} SET {update_field}=%s WHERE {pk_map.get(tbl)}=%s", (update_val, int(pk_val)))
                        if ok: st.success("Updated"); st.rerun()
                        else: st.error(err)
            except Exception as e:
                st.error(e)

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Procedures / Functions / Triggers (Review-3)
# -------------------------
if page == "Procedures/Functions/Triggers":
    st.header("Procedures, Functions & Triggers (Review-3 tests)")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)
    st.markdown("Use these controls to call the stored procedures and functions you created for Review-3. Errors returned are the exact SQL error messages (helpful for screenshots).")

    # Ensure appuser exists
    ensure_appuser_table()

    st.subheader("Call procedure: place_bid")
    pb_buyer = st.number_input("BuyerID", min_value=1, value=1, key="pb_buyer")
    pb_art = st.number_input("ArtworkID", min_value=1, value=1, key="pb_art")
    pb_amount = st.number_input("Amount", min_value=0.01, value=15000.0, key="pb_amount")
    if st.button("CALL place_bid"):
        ok, err = call_proc("place_bid", (int(pb_buyer), int(pb_art), float(pb_amount)))
        if ok:
            st.success("Procedure place_bid executed successfully")
        else:
            st.error(err)

    st.markdown("---")
    st.subheader("Call procedure: close_auction")
    ca_art = st.number_input("ArtworkID to close", min_value=1, value=1, key="ca_art")
    if st.button("CALL close_auction"):
        ok, err = call_proc("close_auction", (int(ca_art),))
        if ok:
            st.success("Auction closed. Winner may be recorded in AuctionWinner.")
        else:
            st.error(err)

    st.markdown("---")
    st.subheader("Call procedure: open_auction")
    oa_art = st.number_input("ArtworkID to open", min_value=1, value=1, key="oa_art")
    if st.button("CALL open_auction"):
        ok, err = call_proc("open_auction", (int(oa_art),))
        if ok:
            st.success("Artwork reopened for auction.")
        else:
            st.error(err)

    st.markdown("---")
    st.subheader("Run function: get_highest_bid(artworkid)")
    gh_art = st.number_input("ArtworkID to check", min_value=1, value=1, key="gh_art")
    if st.button("Run get_highest_bid"):
        try:
            df = run_query_fetch("SELECT get_highest_bid(%s) AS HighestBid", (int(gh_art),))
            st.dataframe(df)
        except Exception as e:
            st.error(e)

    st.markdown("---")
    st.subheader("Trigger test (BEFORE INSERT on Bid)")
    st.markdown("Try placing a very low bid to see trigger block it. The easiest way: call `place_bid` with amount lower than start price.")
    tg_buyer = st.number_input("Test BuyerID", min_value=1, value=1, key="tg_buyer")
    tg_art = st.number_input("Test ArtworkID", min_value=1, value=1, key="tg_art")
    if st.button("Attempt low bid (should fail if trigger is correct)"):
        ok, err = call_proc("place_bid", (int(tg_buyer), int(tg_art), float(1.00)))
        if ok:
            st.warning("Low bid unexpectedly succeeded (trigger may not be installed).")
        else:
            st.success(f"Trigger fired / procedure blocked low bid → {err}")

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Queries: nested / join / aggregate
# -------------------------
if page == "Queries (nested/join/agg)":
    st.header("Required queries (Nested / Join / Aggregate)")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)

    st.subheader("1) Nested Query: Artworks by artists with last name 'Shah' (example)")
    if st.button("Run nested query"):
        try:
            df = run_query_fetch("""
                SELECT Title, ArtworkID, ArtistID
                FROM Artwork
                WHERE ArtistID IN (SELECT ArtistID FROM Artist WHERE Lname = 'Shah')
            """)
            st.dataframe(df)
        except Exception as e:
            st.error(e)

    st.markdown("---")
    st.subheader("2) Join Query: Buyer + Artwork + Bid (top bids)")
    if st.button("Run join query"):
        try:
            df = run_query_fetch("""
                SELECT Buyer.Fname AS Buyer, Artwork.Title AS Artwork, Bid.BidAmount, Bid.BidTime
                FROM Bid
                JOIN Buyer ON Bid.BuyerID = Buyer.BuyerID
                JOIN Artwork ON Bid.ArtworkID = Artwork.ArtworkID
                ORDER BY Bid.BidAmount DESC
                LIMIT 200
            """)
            st.dataframe(df)
        except Exception as e:
            st.error(e)

    st.markdown("---")
    st.subheader("3) Aggregate Query: Counts and Max per Artwork")
    if st.button("Run aggregate query"):
        try:
            df = run_query_fetch("""
                SELECT ArtworkID, COUNT(*) AS BidCount, MAX(BidAmount) AS MaxBid
                FROM Bid
                GROUP BY ArtworkID
            """)
            st.dataframe(df)
        except Exception as e:
            st.error(e)

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# App Users (roles)
# -------------------------
if page == "App Users (roles)":
    st.header("App User Administration")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)
    ensure_appuser_table()

    st.subheader("Create App user")
    with st.form("create_user"):
        uname = st.text_input("Username")
        pwd = st.text_input("Password", type="password")
        role = st.selectbox("Role", ["admin","viewer","staff"])
        create = st.form_submit_button("Create user")
        if create:
            ok, err = run_query_commit("INSERT INTO AppUser(Username,Password,Role) VALUES (%s,%s,%s)", (uname, pwd, role))
            if ok: st.success("AppUser created")
            else: st.error(err)

    st.markdown("---")
    st.subheader("Existing users")
    try:
        df = run_query_fetch("SELECT * FROM AppUser")
        st.dataframe(df)
    except Exception as e:
        st.error(e)

    st.markdown("---")
    st.subheader("Update role / delete user")
    with st.form("updusr"):
        uid = st.number_input("UserID", min_value=1, value=1)
        new_role = st.selectbox("New Role", ["admin","viewer","staff"])
        upd = st.form_submit_button("Update Role")
        if upd:
            ok, err = run_query_commit("UPDATE AppUser SET Role=%s WHERE UserID=%s", (new_role, int(uid)))
            if ok: st.success("Role updated")
            else: st.error(err)
    with st.form("delusr"):
        uid2 = st.number_input("UserID to delete", min_value=1, value=1, key="du")
        dele = st.form_submit_button("Delete User")
        if dele:
            ok, err = run_query_commit("DELETE FROM AppUser WHERE UserID=%s", (int(uid2),))
            if ok: st.success("User deleted")
            else: st.error(err)

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Raw SQL runner (SELECT only)
# -------------------------
if page == "Raw SQL (SELECT only)":
    st.header("Run raw SELECT (testing)")
    st.markdown('<div class="app-card">', unsafe_allow_html=True)
    raw = st.text_area("SQL (only SELECT recommended)", height=160)
    if st.button("Run SQL"):
        if not raw.strip().lower().startswith("select"):
            st.error("Only SELECT statements allowed here for safety.")
        else:
            try:
                df = run_query_fetch(raw)
                st.dataframe(df)
            except Exception as e:
                st.error(e)
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Footer note
# -------------------------
st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
st.markdown("<div class='small-note'>Made for Review-4: CRUD + procedures + functions + triggers + UI. Replace DB credentials in get_conn() before running.</div>", unsafe_allow_html=True)